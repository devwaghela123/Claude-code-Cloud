# villa · v1 (12 Nov 2026)

Luxury residential villas & contemporary tropical modern dwellings. Asset #89 in the AVITOR Standard Kit (Film 04: Exterior Architecture & Street pack).

Build: `cd /tmp && /Users/devwaghela/bpyenv/bin/python "/Users/devwaghela/JIVO DESK/Claude-code-Cloud/assets/standard/villa/build.py"`

## Real Dimensions & Sources
| component | specification | dimensions (W x D x H) | source |
|---|---|---|---|
| contemporary concrete villa | 2-storey cantilevered architectural concrete & teak slat villa | 10200 x 9350 x 7350 mm | Contemporary Luxury Residential Architecture Standards |
| traditional sloped roof kerala | Tropical modern Kerala coastal villa with 35° Mangalore clay tile roof & thinnai colonnade | 10200 x 8670 x 6290 mm | Traditional Kerala Vastu & Tropical Modernism |
| minimalist glass pavilion | Single-storey Miesian flat-roof glass pavilion on terrazzo podium | 10400 x 7900 x 4140 mm | Modernist Pavilion Architecture (Farnsworth / Barcelona Pavilion) |
| AVITOR outdoor heat pump | Rear service yard commercial domestic heat pump unit on concrete pad | 1200 x 500 x 1350 mm (Pad: 1600 x 1000 x 150 mm) | AVITOR Domestic Hydronic Heat Pump Spec |

## Bounds & Stats
- `STD_villa__contemporary_concrete_villa`: 10200.0 x 9200.0 x 7350.0 mm, **5,832 tris**
- `STD_villa__traditional_sloped_roof_kerala`: 10200.0 x 8600.0 x 6290.0 mm, **6,024 tris**
- `STD_villa__minimalist_glass_pavilion`: 10400.0 x 7900.0 x 4140.0 mm, **4,512 tris**
- Total combined triangles across all 3 variants: **16,368 tris** (Well within standard secondary asset budget ≤ 80,000 tris).
- Cycles 720p 3-view contact sheet render time (Apple Silicon CPU, 48 samples): **48.04 s**.

## Variants
1. `contemporary_concrete_villa`:
   - 2-storey cantilevered luxury residence combining board-formed architectural concrete (`concrete_board_formed`) and vertical FSC teak wood slat cladding (`wood_teak_slat_cladding`).
   - Ground level nautical timber deck terrace (`wood_decking_nautical_plank`) leading into a double-bay living pavilion with floor-to-ceiling sliding glass doors (`glass_architectural_clear`) and dark charcoal mullions.
   - 1.8 m forward-cantilevered second-floor master suite slab with recessed warm LED soffit cove strip (`led_soffit_cove_warm`), frameless glass balcony balustrade, and vertical timber architectural sun-louvres.
   - Rear service yard housing an AVITOR outdoor domestic heat pump cabinet (`avitor_outdoor_heat_pump`) with twin fan cowls on a poured concrete equipment pad (`PORT_avitor_heat_pump_pad`).

2. `traditional_sloped_roof_kerala`:
   - Tropical coastal modern vernacular Kerala villa elevated on a 450 mm plinth course.
   - Front verandah (`thinnai`) topped with a polished black granite seating slab (`granite_polished_black`) and supported by a colonnade of 6 sculpted fluted teak wood pillars (`wood_carved_kerala_timber`) with carved timber capitals and header beam.
   - Central double teak entrance door flanked by louvered timber casement windows.
   - 35° pitched hip/gable roof clad in terracotta Mangalore clay tiles (`clay_tile_terracotta_roof`) with cylindrical ridge tile capping and carved wooden fascia eaves.

3. `minimalist_glass_pavilion`:
   - Single-storey Miesian modernist glass pavilion resting on a seamless polished terrazzo podium platform (`terrazzo_terrace_polished`).
   - Ultra-thin blackened steel fascia overhang roof (`steel_fascia_blackened`) with perimeter recessed shadow gap.
   - 8 slender structural blackened steel cruciform columns along the perimeter grid.
   - Recessed floor-to-ceiling ultra-clear glass curtain walls (`glass_architectural_clear`) enclosing an interior freestanding teak slat utility/bath core.

## Origin & Orientation
- **Origin:** (0, 0, 0) at ground entrance centre. Front faces `-Y`.
- Variants spaced at 14.0 m intervals along `+X` (`0.0 m`, `14.0 m`, `28.0 m`).

## Materials
- Concrete & Stone: `concrete_board_formed` (#7E8286, rough 0.78), `granite_polished_black` (#121314, rough 0.08, coat 0.90), `terrazzo_terrace_polished` (#DEDAD0, rough 0.14, coat 0.85)
- Timber & Clay: `wood_teak_slat_cladding` (#7A4B2A, rough 0.45), `wood_carved_kerala_timber` (#563018, rough 0.50), `wood_decking_nautical_plank` (#825434, rough 0.52), `clay_tile_terracotta_roof` (#B04B2F, rough 0.65)
- Metals, Glazing & MEP: `steel_fascia_blackened` (#18191B, metal 0.85, rough 0.38), `window_frame_charcoal` (#1A1C1E), `glass_architectural_clear` (trans 0.96, ior 1.52), `avitor_outdoor_heat_pump` (#D6D3CB), `led_soffit_cove_warm` (emis 12.0)

## Sources
- National Building Code of India (NBC 2016) — Residential Low-Rise & Detached Dwelling Standards
- Laurie Baker / Costford & Tropical Modernist Kerala Architectural Guidelines
- Mies van der Rohe Pavilion Structural Detailing Standards
