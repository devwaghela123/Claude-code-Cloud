# styling_station · v1 (12 Nov 2026)

Professional salon styling station unit (mirror + counter console + integrated lighting + tool holsters). Asset #32 in the AVITOR Standard Kit (Tier 4: Salon / Spa / Gym pack).

Build: `cd /tmp && /Users/devwaghela/bpyenv/bin/python "/Users/devwaghela/JIVO DESK/Claude-code-Cloud/assets/standard/styling_station/build.py"`

## Real Dimensions & Sources
| component | specification | dimensions (W x D x H) | source |
|---|---|---|---|
| overall station envelope | Standard single/double salon station | 900 x 350 x 1950 mm | Takara Belmont Salon Equipment & Furniture Standards |
| mirror height | Working mirror optical field | 820–860 mm W x 1010–1920 mm H | Gamma & Bross Salon Design Guide (Ergonomic eye levels) |
| console counter | Working shelf height & depth | 880 x 320–330 x 60 mm at Z = 790 mm | REM UK Salon Workstation Ergonomics (750–820 mm standard work plane) |
| holster openings | Hairdryer collar & curling iron sleeve | Ø75 mm / Ø40 mm heat-resistant sleeves | Salon industry standard tool cradle sizing |
| tubular footrest | Client foot support bar | Ø28–32 mm bar x 700 mm at Z = 180 mm | Commercial salon furniture safety standards |

## Bounds & Stats
- `STD_styling_station__minimalist`: 885.0 x 324.0 x 1795.0 mm (Z span 0.155 to 1.950 m), **10,228 tris**
- `STD_styling_station__industrial`: 984.0 x 596.0 x 1949.5 mm (Z span 0.000 to 1.950 m), **18,956 tris**
- `STD_styling_station__modern_luxury`: 884.0 x 330.0 x 1950.0 mm (Z span 0.000 to 1.950 m), **10,656 tris**
- Total combined triangles: **39,840 tris** (Well within secondary asset budget ≤ 80,000 tris).
- Cycles 720p frame render time (Apple M-series CPU, 48 samples): **~10.0 s / frame** (Total 3-view contact sheet 32.05 s).

## Variants
1. `minimalist`:
   - Wall-mounted arched mirror with 8mm matte black anodized aluminum edge bezel.
   - Perimeter warm-white (3000K) LED backlight diffuser casting ambient glow onto the wall plane.
   - Floating black oak console shelf with concealed push-to-open drawer.
   - Integrated solid brass hairdryer holster ring with heat-resistant black silicone drop liner, plus curling iron sleeve.
   - Wall-mounted horizontal black steel tubular footrest with flange standoffs.
2. `industrial`:
   - Freestanding double-sided station supported by a heavy 35x35 mm powder-coated steel tubular box frame.
   - 4 heavy industrial adjustable leveling feet at the floor with threaded studs.
   - Twin mirrors (front facing -Y, rear facing +Y) set in blackened steel channel frames with decorative perimeter hex rivets.
   - Central double-sided reclaimed rustic timber cabinet with knurled black iron pull handles and vintage brass keyhole locks.
   - Laser-cut steel side accessory wings with holster rings on both flanks.
   - Twin tubular footrests (front and rear) with non-slip knurled steel grip sleeves.
3. `modern_luxury`:
   - Full-length monolithic bronze mirror (0.860 x 1.920 m) with brushed champagne bronze metal outer frame.
   - Continuous 2700K warm halo rim lighting channel tracing the full perimeter.
   - Cantilevered polished Calacatta white marble shelf with soft pencil bullnose edges.
   - Architectural fluted tambour pedestal base featuring 24 vertical smoked oak half-round slats.
   - Brushed brass plinth trim base at floor.
   - Flush-recessed champagne bronze tool holster ring and luxury socket plate.

## Origin & Ports
- **Origin:** (0, 0, 0) at floor centre. Front faces `-Y` towards the client chair.
- **Ports:**
  - `PORT_power_1`: Electrical supply connection point for integrated LED driver and socket outlets.

## Materials
- Mirrors: `mirror_surface` (silvered, metal 1.0, rough 0.005), `mirror_bronze` (tinted champagne bronze)
- Wood: `black_oak` (#181819, rough 0.45), `reclaimed_timber` (#524032, rough 0.55), `fluted_oak` (#6D5036, rough 0.40)
- Stone: `calacatta_marble` (#F3F3F0, rough 0.10, coat 0.8)
- Metals: `steel_black_matte` (#1E1F21), `steel_industrial_dark` (#2B2C2E, metal 0.75), `brass_champagne` (#C8A563, metal 1.0), `bronze_brushed` (#A88152, metal 1.0), `chrome`, `stainless`
- Lighting: `led_halo_warm` (2700K, emis 12.0), `led_backlight_diffuse` (3000K, emis 6.0)
- Accessories: `silicone_black` (#1F2022, rough 0.65)

## Sources
- Takara Belmont Salon Equipment & Furniture Technical Catalog (Station layouts & ergonomic heights) — https://www.takarabelmont.com
- Gamma & Bross Spa & Salon Equipment Specs (Minimale & Luxury collection dimensions) — https://www.gammabross.com
- REM UK Salon Styling Units Technical Datasheet — https://www.rem.co.uk
- EN 60598-2-1 / CE Salon lighting and integrated electrical outlet requirements.
