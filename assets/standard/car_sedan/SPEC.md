# car_sedan · v1 (12 Nov 2026)

Modern exterior vehicles - Passenger Sedan Collection (Asset #92 in the AVITOR Standard Kit).

Build: `cd /tmp && /Users/devwaghela/bpyenv/bin/python "/Users/devwaghela/JIVO DESK/Claude-code-Cloud/assets/standard/car_sedan/build.py"`

## Real Dimensions & Sources
| component | specification | dimensions (W x D x H) | source |
|---|---|---|---|
| executive luxury sedan | Full-size premium luxury 4-door sedan with long wheelbase | 1880.0 x 4950.0 x 1460.0 mm (Wheelbase 2980 mm) | Mercedes-Benz E-Class / S-Class / BMW 5-Series |
| modern family sedan | Contemporary midsize fastback 4-door sedan | 1820.0 x 4700.0 x 1450.0 mm (Wheelbase 2820 mm) | Hyundai Sonata / Honda Accord / Audi A5 Sportback |
| midsize compact sedan | Classic 3-box notchback 4-door sedan | 1750.0 x 4500.0 x 1480.0 mm (Wheelbase 2680 mm) | Honda City / Toyota Corolla / Volkswagen Virtus |
| passenger sedan wheels | 16" classic alloy, 18" dual-tone V-spoke, 19" multi-spoke turbine | Tire Ø630–700 mm, rim 16–19" | ETRTO / ISO 4000-1 passenger tire standards |

## Bounds & Stats
- `STD_car_sedan__executive_luxury_sedan`: 2146.5 x 4966.0 x 1508.2 mm (including side mirrors), **25,820 tris**
- `STD_car_sedan__modern_family_sedan`: 2084.7 x 4758.0 x 1511.1 mm, **21,156 tris**
- `STD_car_sedan__midsize_compact_sedan`: 2012.6 x 4514.0 x 1529.5 mm, **21,292 tris**
- Total combined triangles across all 3 variants: **68,268 tris** (Well within standard secondary asset budget ≤ 80,000 tris).
- Cycles 720p 3-view contact sheet render time (Apple Silicon CPU, 48 samples): **369.57 s**.

## Variants
1. `executive_luxury_sedan`:
   - Full-size flagship luxury sedan in Deep Obsidian Sapphire metallic paint (`car_paint_obsidian_sapphire`) with full chrome daylight opening (DLO) window surrounds, lower chrome rocker blades, and cognac leather cabin upholstery (`car_leather_cognac`).
   - Prestigious long hood with central chrome spine and chrome-surrounded waterfall matrix grille featuring 11 vertical chrome slats (`chrome`) and lower ADAS radar sensor plate.
   - Multi-beam LED matrix headlights (`car_led_white`) housing 3 crystalline projector modules per side under clear polycarbonate lenses.
   - 19" multi-spoke turbine alloy wheels (`car_alloy_machined`) with ventilated brake discs and gold-bronze calipers (`car_caliper_bronze`).
   - Panoramic tinted glass roof (`car_glass_panoramic`) and rear trunk decklid with horizontal chrome garnish bar and dual integrated trapezoidal chrome exhaust tips.

2. `modern_family_sedan`:
   - Contemporary midsize fastback sedan in Liquid Titanium Silver Pearl (`car_paint_titanium_silver`) with piano-black aero skirts and window trim (`car_gloss_black`).
   - Wide parametric gloss-black sport grille, side air-curtain intakes, and angular LED projector headlamps connected by a front horizontal accent bar.
   - Sweeping coupe-like 6-light fastback greenhouse with a shallow 21° rear window slope and aerodynamic gloss-black roof shark fin antenna.
   - Short fastback rear decklid topped by an integrated gloss-black ducktail lip spoiler, full-width rear LED taillight strip (`car_led_red`), and lower multi-fin rear diffuser.
   - 18" dual-tone machined V-spoke alloy wheels.

3. `midsize_compact_sedan`:
   - Classic 3-box notchback passenger sedan in Royal Burgundy metallic paint (`car_paint_royal_burgundy`).
   - Clean horizontal-slat chrome radiator grille with central badge, lower fog lamp bezels, and multi-reflector headlamps with amber turn indicators (`car_halogen_amber`).
   - Upright 3-box cabin greenhouse with distinct C-pillar notchback break, body-color mirrors with integrated amber turn signal strips, and signature chrome beltline trim along the lower window sills.
   - Clean horizontal trunk decklid with split combination ruby/reverse taillight clusters and a single polished chrome exhaust pipe.
   - 16" classic 6-spoke silver alloy wheels.

## Origin & Orientation
- **Origin:** (0, 0, 0) at ground contact level (bottom of tires at Z = 0). Front faces `-Y`.
- Variants spaced along X axis: Executive Luxury at `0.0 m`, Modern Family Fastback at `3.4 m`, Midsize Compact at `6.8 m`.

## Materials
- Exterior Paint: `car_paint_obsidian_sapphire` (#141E2B, metal 0.88, rough 0.14, coat 0.95), `car_paint_titanium_silver` (#8C949E, metal 0.85, rough 0.18, coat 0.90), `car_paint_royal_burgundy` (#681822, metal 0.72, rough 0.18, coat 0.88), `car_gloss_black` (#0C0D0E, rough 0.10, coat 1.0)
- Trim & Metals: `chrome`, `car_alloy_machined` (#C0C5CA, metal 0.90, rough 0.22), `car_underbody_dark` (#1F2124, rough 0.70), `car_grille_dark` (#16181A, rough 0.55)
- Glazing & Lenses: `car_glass_tinted` (trans 0.90, rough 0.02, ior 1.52), `car_glass_panoramic` (trans 0.82), `car_glass_clear` (trans 0.98), `car_taillight_lens` (trans 0.85, ruby red emission)
- Illumination: `car_led_white` (emis 16.0), `car_led_red` (emis 14.0), `car_halogen_amber` (emis 9.0)
- Running Gear & Interior: `car_tire_rubber` (#151617, rough 0.68), `car_brake_disc` (metal 0.95), `car_caliper_bronze` (#A87E38), `car_leather_cognac` (#6E4226), `car_interior_dark` (#1A1B1D)

## Standards & References
- ISO 3833: Road vehicles — Types — Terms and definitions (Saloon / Sedan / Fastback Sedan)
- ETRTO Standards Manual — Passenger Car Tires & Rims
- SAE J1100: Motor Vehicle Dimensions
