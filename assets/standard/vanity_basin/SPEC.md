# vanity_basin · v1 (12 Nov 2026)

Commercial salon & spa restroom vanity with basin, mirror, and fixtures. Asset #42 in the AVITOR Standard Kit (Tier 4: Salon / Spa / Gym pack).

Build: `cd /tmp && /Users/devwaghela/bpyenv/bin/python "/Users/devwaghela/JIVO DESK/Claude-code-Cloud/assets/standard/vanity_basin/build.py"`

## Real Dimensions & Sources
| component | specification | dimensions (W x D x H) | source |
|---|---|---|---|
| monolithic travertine | Carved stone trough vanity & arched mirror | 1200 x 520 x 1530 mm (Z = 0.63 to 1.90 m) | Salvatori Monolithic Stone Basins / Antonio Lupi |
| dual wash terrazzo | White terrazzo twin vanity with round mirrors | 1200 x 782 x 1234 mm (Z = 0.44 to 1.67 m) | Boffi / Agape Italian Spa Restroom Furniture |
| industrial concrete | Cast charcoal trough on steel tube frame | 1200 x 520 x 1880 mm (Z = 0.00 to 1.88 m) | Kast Concrete Basins / Kohler Industrial Standards |
| travertine apron trough | Carved travertine trough with ramp drain | 1200 x 520 x 180 mm, 960x360 mm basin cavity | European luxury stone masonry standards |
| undermount sinks | Twin rectangular matte black ceramic bowls | 420 x 340 x 140 mm each, clicker pop-up drain | Duravit / Kohler Undermount Basin specifications |
| fluted walnut drawers | American walnut twin vanity storage | 1160 x 500 x 360 mm casing, fluted fronts | Architectural joinery & commercial millwork |
| concrete trough sink | Cast dark concrete basin on 32 mm steel tube | 1200 x 520 x 160 mm trough on 690 mm high stand | Commercial restroom ADA/universal design height |
| sensor faucet | Wall-mounted infrared electronic spout | Ø55 mm escutcheon, 200 mm spout reach | Franke / Sloan Commercial Sensor Faucets |

## Bounds & Stats
- `STD_vanity_basin__monolithic_travertine`: 1200.0 x 520.0 x 1530.0 mm, **3,152 tris**
- `STD_vanity_basin__dual_wash_terrazzo`: 1200.0 x 782.0 x 1234.0 mm, **6,344 tris**
- `STD_vanity_basin__industrial_concrete`: 1200.0 x 520.0 x 1880.0 mm, **10,236 tris**
- Total combined triangles across all 3 variants: **19,732 tris** (Well within secondary asset budget ≤ 80,000 tris).
- Cycles 720p frame render time (Apple M-series CPU, 48 samples): **~9.3 s / frame** (Total 3-view contact sheet 27.96 s).

## Variants
1. `monolithic_travertine`:
   - Monolithic carved Italian travertine stone apron counter (`stone_travertine_veined`, 1200 x 520 x 180 mm) with an integrated sloping ramp drain floor and rear concealed linear drainage slot.
   - Minimalist floating under-counter towel bar in brushed bronze (`bronze_satin_faucet`) with a draped waffle cotton guest hand towel.
   - Wall-mounted brushed bronze electronic infrared sensor spout with downward aerator nozzle.
   - Elegant tall arched mirror (750 x 950 mm) in a slim brushed bronze perimeter frame with warm 2700K rear LED halo rim lighting casting illumination against the back wall.
   - Concealed wall P-trap drainage piping in brushed bronze.
2. `dual_wash_terrazzo`:
   - White terrazzo composite countertop slab (`terrazzo_white_composite`, 1200 x 540 x 40 mm) with polished rounded edges.
   - Twin undermount matte black ceramic rectangular basin bowls (`ceramic_matte_black`) with matte black pop-up clicker drains.
   - Two tall deck-mounted modern matte black single-lever gooseneck faucets (`faucet_matte_black`) with cylindrical bodies and pin lever handles.
   - Double-drawer floating vanity cabinet below counter in fluted American walnut (`walnut_fluted_timber`) with minimalist recessed black edge lip handles.
   - Twin circular LED backlit mirrors (Ø500 mm each) with matte black slim bezels and rear halo lighting discs.
3. `industrial_concrete`:
   - Cast dark charcoal micro-concrete monolithic trough sink (`concrete_cast_dark`, 1200 x 520 x 160 mm) with a central stainless steel waste strainer drain.
   - Heavy blackened steel square-tube frame base (32 x 32 mm) with welded corner legs and a lower slatted blackened steel shelf tier staged with 3 rolled waffle spa towels.
   - Two wall-mounted industrial raw brass cross-handle faucets (`brass_industrial_raw`) with curved gooseneck spouts and knurled cross handles.
   - Rectangular blackened steel-framed mirror (1100 x 750 mm) with exposed corner hex assembly bolts.
   - Dual overhead industrial tubular brass cage wall sconces with amber incandescent tube bulbs.
   - Exposed industrial chrome P-trap and waste tailpiece beneath sink.

## Origin & Orientation
- **Origin:** (0, 0, 0) at floor level against wall (wall is at `Y = 0`, vanity projects into `-Y`, mirrors and basins face `-Y`).
- **Ports:**
   - `PORT_water_hot_1`: Hot water supply connection.
   - `PORT_water_cold_1`: Cold water supply connection.
   - `PORT_drain_1`: P-trap waste drain connection point.
   - `PORT_power_1`: Electrical supply port for LED drivers and wall sconces.

## Materials
- Stone, Terrazzo & Concrete: `stone_travertine_veined` (#D4C4AB, rough 0.45), `terrazzo_white_composite` (#ECE8E0, rough 0.32), `concrete_cast_dark` (#4A4B4D, rough 0.60)
- Woodwork: `walnut_fluted_timber` (#3B261A, rough 0.45)
- Sanitary Ceramic: `ceramic_matte_black` (#1C1D1E, rough 0.35)
- Fixture Metals: `bronze_satin_faucet` (#7A5D3E, metal 1.0, rough 0.25), `faucet_matte_black` (#1E1F21, rough 0.38), `steel_blackened_tube` (#1F2022, rough 0.42), `brass_industrial_raw` (#B6914E, metal 1.0, rough 0.28), `chrome`, `stainless`
- Mirrors & Optics: `mirror_surface` (metal 1.0, rough 0.005), `sensor_window_dark`
- Lighting: `led_mirror_glow` (2700K warm halo glow, emis 14.0)
- Linens: `cotton_waffle_towel` (#E6E4DF, rough 0.85)

## Sources
- Salvatori Monolithic Natural Stone Restroom Basins & Vanities — https://www.salvatoriofficial.com
- Antonio Lupi Design (Albume / Introverso / Flumood Basins) — https://www.antoniolupi.it
- Boffi Italian Bathroom Systems & Wood Fluted Vanities — https://www.boffi.com
- Kast Concrete Basins (Contemporary Cast Concrete Sinks) — https://www.kastconcretebasins.com
- ADA Standards for Accessible Design §606 (Lavatories & Sinks) — https://www.ada.gov
