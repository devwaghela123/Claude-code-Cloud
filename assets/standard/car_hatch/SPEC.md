# car_hatch · v1 (12 Nov 2026)

Modern exterior vehicles - Compact Hatchback Collection (Asset #91 in the AVITOR Standard Kit).

Build: `cd /tmp && /Users/devwaghela/bpyenv/bin/python "/Users/devwaghela/JIVO DESK/Claude-code-Cloud/assets/standard/car_hatch/build.py"`

## Real Dimensions & Sources
| component | specification | dimensions (W x D x H) | source |
|---|---|---|---|
| modern compact electric hatch | Aerodynamic 5-door electric C-segment hatchback | 1780.0 x 4100.0 x 1560.0 mm (Wheelbase 2650 mm) | Volkswagen ID.3 / Cupra Born / MG4 EV |
| budget city hatchback | Everyday urban 5-door B-segment subcompact hatchback | 1680.0 x 3800.0 x 1510.0 mm (Wheelbase 2450 mm) | Suzuki Swift / Hyundai i10 / Renault Clio |
| subcompact crossover | Rugged B-segment crossover hatchback with raised clearance | 1800.0 x 4200.0 x 1620.0 mm (Wheelbase 2600 mm, Clearance 190 mm) | Volkswagen T-Cross / Toyota Yaris Cross / Hyundai Kona |
| standard wheels & tires | 15" steel hubcap, 17" rugged alloy, 18" EV aerodisc | Tire Ø590–690 mm, rim 15–18" | ETRTO / ISO 4000-1 passenger tire standards |

## Variants
1. `modern_compact_electric_hatch`:
   - 5-door dedicated EV hatchback in Glacier Teal metallic paint (`car_paint_glacier_teal`) with piano black roof and pillars.
   - Closed aerodynamic flush front nosecone (no traditional radiator opening), full-width horizontal white LED lightbar connecting slim LED matrix headlights.
   - Flush electronic recessed door handles, aerodynamic side mirrors with integrated LED turn signals.
   - Directional aerodynamic turbine disc wheel covers (18" EV aerodiscs) reducing drag, ventilated brake discs with red calipers.
   - Panoramic full-length tinted glass roof with black glass framing.
   - Floating rear roof spoiler with gloss black side winglets and central LED CHMSL brake light.
   - Clean rear aerodynamic diffuser with vertical fins (pure EV, zero exhaust cutouts).

2. `budget_city_hatchback`:
   - Everyday urban subcompact hatchback in vibrant Chili Red gloss paint (`car_paint_chili_red`).
   - Hexagonal honeycomb radiator grille with chrome central accent bar and brand badge.
   - Multi-reflector halogen projector headlamps with amber corner turn indicators and lower fog lamp bezels.
   - Traditional textured black pull door handles, stamped steel roof with longitudinal stiffener swage lines.
   - Slanted 45° rear roof whip antenna for radio reception.
   - 15" dark steel wheels fitted with 8-spoke silver plastic hubcaps.
   - Rear hatch window with articulated wiper blade and arm; single downturned polished exhaust tip.

3. `subcompact_crossover`:
   - Rugged crossover hatchback in Desert Sand Gold metallic paint (`car_paint_sand_gold`) with contrast Obsidian Black roof.
   - Raised 190 mm ground clearance for light all-road versatility.
   - Heavy-duty matte black textured protective cladding on all 4 wheel arches, lower door rocker sills, and bumper aprons.
   - Satin silver front chin skid plate and rear underbody skid plate with dual decorative exhaust diffuser vents.
   - Longitudinal silver anodized tubular roof utility rails on raised black stanchions.
   - Split-level front lighting: upper slim daytime running light eyebrows, lower bumper-mounted projector headlights.
   - 17" diamond-cut dual-spoke alloy wheels with all-terrain tread pattern.

## Origin & Orientation
- **Origin:** (0, 0, 0) at ground contact level (bottom of tires at Z = 0). Front faces `-Y`.
- Variants spaced along X axis: EV at 0.0 m, Budget City at 3.2 m, Crossover at 6.4 m.

## Materials
- Exterior Paint: `car_paint_glacier_teal` (#287A8C, metal 0.75, rough 0.18, coat 0.85), `car_paint_chili_red` (#BA1616, metal 0.40, rough 0.18, coat 0.85), `car_paint_sand_gold` (#B69F78, metal 0.80, rough 0.20, coat 0.80), `car_gloss_black` (#0C0D0E, rough 0.10, coat 1.0)
- Body Trim & Plastics: `car_cladding_dark` (#212326, rough 0.72, bump 0.06), `car_grille_mesh` (#18191B, rough 0.60), `car_silver_satin` (#B0B4B8, metal 0.85, rough 0.28), `chrome`
- Glazing & Lenses: `car_glass_tinted` (trans 0.90, rough 0.02, ior 1.52), `car_glass_panoramic` (trans 0.82), `car_glass_clear` (trans 0.98), `car_taillight_lens` (trans 0.85, ruby red emission)
- Illumination: `car_led_white` (emis 16.0), `car_led_red` (emis 14.0), `car_halogen_amber` (emis 8.0)
- Running Gear: `car_tire_rubber` (#151617, rough 0.68), `car_brake_disc` (metal 0.95), `car_caliper_red`, `car_interior_dark` (#1A1B1D), `car_license_plate`

## Standards & References
- ISO 3833: Road vehicles — Types — Terms and definitions
- ETRTO Standards Manual — Passenger Car Tires & Rims
- Volkswagen AG ID.3 Technical Specifications (2024)
- Suzuki Motor Corporation Swift Technical Data (2024)
- Toyota Motor Corporation Yaris Cross Dimensions & Capacities
