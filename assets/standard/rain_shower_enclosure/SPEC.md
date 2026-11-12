# rain_shower_enclosure · v1 (12 Nov 2026)

Luxury commercial hotel walk-in and enclosed frameless/framed rain shower enclosure assemblies. Asset #49 in the AVITOR Standard Kit (Film 03: Hotel & Restaurant pack).

Build: `cd /tmp && /Users/devwaghela/bpyenv/bin/python "/Users/devwaghela/JIVO DESK/Claude-code-Cloud/assets/standard/rain_shower_enclosure/build.py"`

## Real Dimensions & Sources
| component | specification | dimensions (W x D x H) | source |
|---|---|---|---|
| luxury frameless suite | 10 mm ultra-clear glass + brass pivot door + niche | 1202.5 x 1039.0 x 2152.0 mm (glass H: 2050 mm) | Dornbracht / Kohler Hospitality Suites |
| industrial crittall grid | Black aluminum grid + top roller sliding door | 1200.0 x 1020.0 x 2150.0 mm | Crittall / Duscholux Commercial Screens |
| curved walkin minimal | Frameless curved 90° radius glass + chrome channel | 1213.2 x 1000.0 x 2240.0 mm | Matki Boutique / Hansgrohe Axor Luxury Wetrooms |
| standard hotel enclosure | Commercial luxury guestroom shower footprint | 1200 x 900–1000 x 2100–2250 mm | Marriott / Four Seasons Design & Construction Standards |
| rain showerhead | Ultra-slim overhead rain shower plates | Ø250–300 mm round / 250 x 250 mm square | Hansgrohe Raindance / Dornbracht MEM Standards |
| linear trench drain | Low-profile curbless floor trench drain | 1000 x 80 x 15 mm | Schlüter-Systems KERDI-LINE / Viega Advantix |

## Bounds & Stats
- `STD_rain_shower_enclosure__luxury_frameless_gold`: 1202.5 x 1039.0 x 2152.0 mm, **13,264 tris**
- `STD_rain_shower_enclosure__industrial_black_grid`: 1200.0 x 1020.0 x 2150.0 mm, **12,040 tris**
- `STD_rain_shower_enclosure__curved_walkin_minimal`: 1213.2 x 1000.0 x 2240.0 mm, **4,740 tris**
- Total combined triangles across all 3 variants: **30,044 tris** (Well within secondary asset budget ≤ 80,000 tris).
- Cycles 720p frame render time (Apple M-series CPU, 48 samples): **~13.1 s / frame** (Total 3-view contact sheet 39.20 s).

## Variants
1. `luxury_frameless_gold`:
   - Calacatta gold marble architectural wall substrate and low-profile curbless floor tray.
   - 10 mm tempered ultra-clear low-iron glass fixed return panel and front pivot door.
   - Heavy-duty brushed brass pivot hinges, wall/floor clamps, 450 mm vertical cylindrical door pull, and top square stabilizer header bar.
   - Recessed marble toiletries niche with warm 3000K LED glow reveal and luxury amber glass shampoo/conditioner pump bottles.
   - Exposed brushed brass thermostatic dual-knob mixer, vertical riser pipe, Ø300 mm ultra-slim round rainhead, and docked handheld wand.
   - 1000 mm brushed brass linear trench drain with laser-cut drainage slots.
2. `industrial_black_grid`:
   - Dark charcoal slate architectural wall slab and curbless tray.
   - Crittall-style matte black powder-coated aluminum perimeter frame with multi-pane grid mullions.
   - Top-hung industrial roller sliding door mechanism with Ø70 mm exposed black wheels on tubular rail and 600 mm ladder pull handle.
   - Matte black square thermostatic shower system with 250 x 250 mm square overhead rainhead and wall wire shampoo basket with black cosmetic bottles.
   - Matte black linear shower drain.
3. `curved_walkin_minimal`:
   - Warm honed travertine tile wall slab and curbless wet floor.
   - Frameless 10 mm clear glass walk-in screen with smooth 90° radius curved splash return (700 mm wide open curbless entrance).
   - Slim polished chrome floor U-channel and 45° diagonal round wall stabilizer tie-bar.
   - Flush travertine tile-insert linear slot drain.
   - Flush ceiling-mounted chrome drop arm with Ø250 mm round chrome rainhead, minimalist round single-lever mixer, and floating glass shampoo shelf.

## Origin & Orientation
- **Origin:** (0, 0, 0) at floor level against back wall (wall is at `Y = 0`, enclosure extends into `-Y`, user faces `+Y` / front faces `-Y`).
- **Ports:**
   - `PORT_water_cold`: Cold water supply feed.
   - `PORT_water_hot`: Hot water supply feed.
   - `PORT_drain`: Floor wastewater drainage outlet at linear trench drain.

## Materials
- Architectural Stones: `marble_calacatta_shower` (#F5F4F0, rough 0.18, coat 0.65), `slate_stone_shower` (#282A2E, rough 0.55), `travertine_honed_shower` (#D7CCA8, rough 0.45)
- Glazing: `glass_clear_shower_10mm` (trans 0.92, rough 0.012, ior 1.52), `glass_crittall_10mm` (trans 0.90, rough 0.015, ior 1.52)
- Hardware Metals: `brass_satin_gold_hardware` (#D1AF5B, metal 1.0, rough 0.22), `aluminum_matte_black_crittall` (#191A1C, rough 0.38), `chrome`, `stainless_shower_drain` (#D4D8DC, metal 1.0)
- Accents & Lighting: `led_niche_warm_glow` (emis 14.0), `amber_glass_bottle` (#96511B, trans 0.82), `black_cosmetic_bottle` (#121314), `silicone_spray_nozzles` (#808488), `shower_hose_spiral` (#B0B4B8)

## Sources
- Dornbracht Luxury Hospitality Rain Shower Solutions — https://www.dornbracht.com
- Kohler Commercial Hospitality Shower Enclosures & Doors — https://www.kohler.com
- Hansgrohe Axor & Raindance Architectural Specifications — https://www.hansgrohe.com
- Crittall Architectural Glazing Systems — https://www.crittall-windows.co.uk
- Marriott International / Four Seasons Global Design Standards (Section 08 88 00 / 10 28 00)
- Schlüter-Systems KERDI-LINE Linear Floor Drain Specifications
