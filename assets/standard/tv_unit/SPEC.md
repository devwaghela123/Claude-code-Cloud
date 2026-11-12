# tv_unit · v1 (12 Nov 2026)

Architectural residential living room media walls, mid-century credenzas, and modular entertainment units. Asset #76 in the AVITOR Standard Kit (Film 01 Residential Support pack).

Build: `cd /tmp && /Users/devwaghela/bpyenv/bin/python "/Users/devwaghela/JIVO DESK/Claude-code-Cloud/assets/standard/tv_unit/build.py"`

## Real Dimensions & Sources
| component | specification | dimensions (W x D x H) | source |
|---|---|---|---|
| floating slatted media wall | 2600 x 450 mm wall-mounted acoustic walnut slat console with travertine credenza & 65" OLED TV | 2600 x 450 x 1800 mm (65" TV: 1438 x 809 mm, credenza H: 300 mm) | Molteni&C Pass-Word / Rimadesio Modulor Media Wall |
| midcentury credenza tv stand | 2000 x 450 mm freestanding teak credenza on tapered legs with cane doors & 55" 4K TV | 2000 x 450 x 1415 mm (credenza H: 650 mm, 55" TV: 1218 x 685 mm) | Finn Juhl / Carl Hansen & Søn Mid-Century Sideboards |
| modern modular bookcase media | 2800 x 420 mm full-wall modular unit with matte white base, oak shelving & 75" frameless TV | 2800 x 420 x 2100 mm (base H: 504 mm, 75" TV: 1649 x 928 mm) | Poliform Wall System / Porro Modern Bookcase Media |
| media viewing ergonomics | Seated eye-level screen center height, credenza depth, and VESA wall clearance | TV center H: 1065–1180 mm, depth: 420–450 mm | SMPTE / THX Home Theater Viewing Standards / EN 14749 |

## Bounds & Stats
- `STD_tv_unit__floating_slatted_media_wall`: 2600.0 x 450.0 x 1800.0 mm, **10,592 tris**
- `STD_tv_unit__midcentury_credenza_tv_stand`: 2000.0 x 450.0 x 1414.6 mm, **7,484 tris**
- `STD_tv_unit__modern_modular_bookcase_media`: 2800.0 x 420.0 x 2100.0 mm, **9,040 tris**
- Total combined triangles across all 3 variants: **27,116 tris** (Well within standard asset budget ≤ 80,000 tris).
- Cycles 720p 3-view contact sheet render time (Apple Silicon CPU, 48 samples): **92.77 s**.

## Variants
1. `floating_slatted_media_wall`:
   - 2600 x 450 x 1800 mm architectural wall-mounted media console with 65 vertical American walnut acoustic slats (`wood_walnut_acoustic`) over a black PET acoustic felt backing (`felt_acoustic_black`).
   - Recessed honed travertine stone floating low credenza (`stone_travertine_honed`, 2600 x 450 x 300 mm) with four mitered flip-down storage drawers.
   - Wall-recessed 65" OLED television (`screen_oled_antiglare`) in a slim anodized black metal chassis (`metal_bezel_anodized`), paired with a 1120 mm Dolby Atmos acoustic mesh soundbar (`fabric_soundbar_acoustic`).
   - Warm 2700K perimeter LED backlight halo (`led_ambient_warm_2700k`) around the acoustic panel and under the floating credenza.
2. `midcentury_credenza_tv_stand`:
   - 2000 x 450 x 650 mm freestanding low-profile warm teak credenza (`wood_teak_warm`) on five angled tapered solid wood legs fitted with brushed brass ferrules (`brass_brushed_midcentury`).
   - Dual sliding doors featuring woven natural rattan cane webbing infill panels (`cane_rattan_webbing`) and recessed brushed brass oval finger cup pulls, flanking an open central media bay.
   - Tabletop 55" 4K smart OLED television mounted on a central swivel pedestal stand (overall height 1414.6 mm).
3. `modern_modular_bookcase_media`:
   - 2800 x 420 x 2100 mm full-wall modular living room entertainment unit combining closed matte chalk white push-to-open base cabinets (`lacquer_matte_chalk`) with a 24 mm natural oak worktop (`wood_oak_modular`).
   - Flanking open oak bookcase towers and an overhead 3-cubby bridge shelf styled with linen-bound architecture books (`book_linen_navy`, `book_linen_ochre`) and artisanal terracotta and sage ceramic vessels (`ceramic_vase_terracotta`, `ceramic_vessel_sage`).
   - Wall-mounted 75" frameless television centered in the main viewing niche.

## Origin & Orientation
- **Origin:** (0, 0, 0) at floor level against back wall (wall at `Y = 0`, unit extends forward into `-Y`).
- Front facing `-Y` towards viewer.

## Materials
- Woods & Cane: `wood_walnut_acoustic` (#4A3223, rough 0.42), `wood_teak_warm` (#8A5432, rough 0.38, coat 0.2), `wood_oak_modular` (#C4A882, rough 0.45), `cane_rattan_webbing` (#C9AD82, rough 0.58).
- Stone & Lacquer: `stone_travertine_honed` (#D8CFC0, rough 0.40), `lacquer_matte_chalk` (#ECEAE4, rough 0.30, coat 0.15), `felt_acoustic_black` (#161719, rough 0.88).
- Electronics & Metals: `screen_oled_antiglare` (#060709, rough 0.12, coat 0.85), `metal_bezel_anodized` (#18191B, metal 0.90), `fabric_soundbar_acoustic` (#222428), `brass_brushed_midcentury` (#CCA656, metal 1.0), `led_ambient_warm_2700k` (emis 9.0).
- Decor: `ceramic_vase_terracotta` (#B86B4B), `ceramic_vessel_sage` (#8B9889), `book_linen_navy` (#26354A), `book_linen_ochre` (#C4914B), `book_pages_cream` (#E8E2D5).

## Sources
- Poliform Wall System Living Room Architecture — https://www.poliform.it
- Molteni&C Pass-Word & 505 Up Modular Systems — https://www.molteni.it
- Rimadesio Modulor & Self Bold Credenza Systems — https://www.rimadesio.it
- SMPTE / THX Home Theater Display Ergonomics & VESA FDMI Standards
