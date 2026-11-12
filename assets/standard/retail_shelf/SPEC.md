# retail_shelf · v1 (12 Nov 2026)

Commercial salon and spa retail product display shelving unit with integrated LED lighting. Asset #38 in the AVITOR Standard Kit (Tier 4: Salon / Spa / Gym pack).

Build: `cd /tmp && /Users/devwaghela/bpyenv/bin/python "/Users/devwaghela/JIVO DESK/Claude-code-Cloud/assets/standard/retail_shelf/build.py"`

## Real Dimensions & Sources
| component | specification | dimensions (W x D x H) | source |
|---|---|---|---|
| overall unit envelope | 4-foot commercial retail display tower | 1199–1200 x 380–386 x 2097–2100 mm | Gamma & Bross / Takara Belmont Retail Display Catalog |
| shelf spacing | 5 display tiers (350–400 mm vertical clearance) | 1140 x 340–350 x 10–32 mm | Professional salon retail merchandising standards |
| lower credenza cabinet | Closed overstock storage base | 1140 x 350 x 410 mm (Z = 40 to 460 mm) | Commercial store fixture design guidelines |
| under-shelf LED strip | 3000K warm white downlight channel | 1100 x 10 x 6 mm recessed along front underside | Architectural retail display lighting standards |
| retaining lip rail | Anti-fall bottle security barrier | Ø12 mm tube x 1120 mm at Z + 35 mm | Commercial retail display seismic/safety standards |

## Bounds & Stats
- `STD_retail_shelf__minimalist_brass`: 1200.0 x 380.0 x 2097.0 mm, **16,196 tris**
- `STD_retail_shelf__industrial_steel`: 1199.0 x 386.0 x 2100.0 mm, **19,976 tris**
- `STD_retail_shelf__luxury_backlit`: 1200.0 x 380.0 x 2100.0 mm, **19,460 tris**
- Total combined triangles across all 3 variants: **55,632 tris** (Well within secondary asset budget ≤ 80,000 tris).
- Cycles 720p frame render time (Apple M-series CPU, 48 samples): **~17.2 s / frame** (Total 3-view contact sheet 51.18 s).

## Variants
1. `minimalist_brass`:
   - Brushed champagne brass tubular framework (`brass_champagne_retail`, Ø28 mm posts) with leveler glides.
   - 4 floating white micro-textured shelves (`white_micro_shelf`) with integrated 3000K under-shelf warm LED lighting channels.
   - Lower credenza storage cabinet (1140 x 350 x 410 mm) with two push-to-open flush doors and brass reveal shadow gap.
   - Merchandised with amber apothecary bottles, frosted serum droppers, and matte black pump bottles.
2. `industrial_steel`:
   - Heavy matte black steel angle-iron framework (`steel_black_industrial`, 35 x 35 x 4 mm) with exposed stainless hex fasteners.
   - Perforated blackened steel back mesh panel (`perf_steel_mesh`).
   - 5 solid reclaimed dark oak timber shelves (`reclaimed_dark_oak`, 32 mm thick) with front steel retaining lip rails.
   - Displayed salon haircare bottles across multiple tiers.
3. `luxury_backlit`:
   - Polished mirror nickel box framework (`nickel_polished`).
   - Full-height fluted smoked glass backing panel (`glass_fluted_smoked`, 1150 x 12 x 2020 mm).
   - Continuous warm 2700K perimeter LED halo channel casting luminous illumination through the fluted glass.
   - 5 floating clear tempered glass shelves (`glass_shelf_clear`, 10 mm thick) supported on polished nickel clamping brackets.

## Origin & Orientation
- **Origin:** (0, 0, 0) at floor centre. Front faces `-Y` (shelves and displayed retail bottles face `-Y`).
- **Ports:**
  - `PORT_power_1`: Electrical supply port at `(0.500, 0.150, 0.080)` for integrated LED drivers.

## Materials
- Framework & Metals: `brass_champagne_retail` (#C8A563, metal 1.0, rough 0.22), `steel_black_industrial` (#1C1D1F), `nickel_polished` (#D0D3D6, metal 1.0, rough 0.10), `perf_steel_mesh`, `stainless`, `chrome`
- Surfaces & Woods: `white_micro_shelf` (#F3F3F0, rough 0.35), `reclaimed_dark_oak` (#423223, rough 0.55), `glass_fluted_smoked`, `glass_shelf_clear`
- Retail Packaging: `bottle_amber_glass`, `bottle_frosted_white`, `bottle_matte_black`
- Lighting: `led_shelf_warm` (3000K, emis 12.0), `led_halo_backlit` (2700K, emis 14.0)

## Sources
- Gamma & Bross Retail Display Units (Shelving & display towers) — https://www.gammabross.com
- Takara Belmont Salon Interior & Retail Furniture Catalog — https://www.takarabelmont.com
- REM UK Salon Retail Display Units Technical Datasheet — https://www.rem.co.uk
- IES RP-2-20 Recommended Practice for Lighting Retail Spaces.
