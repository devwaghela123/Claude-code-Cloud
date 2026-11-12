# hw_tank · v1 (12 Nov 2026)

AVITOR commercial & residential hot-water storage tank (300 L and 500 L variants).
Vertical insulated cylindrical tank on three vibration-isolated steel legs: light-grey powder-coat jacket (`#E6E6DF`, AVITOR cabinet colour), dark graphite domed caps (`#2B2C2D`) with rolled stiffening beads, bold red hot-water identification band with crisp white typography, AVITOR wordmark, dual temperature & pressure dial gauge (0–120 °C / 0–10 bar), brass and stainless steel nozzles grouped at 75° azimuth (front-right), top-mounted T&P relief valve with blow-down drain, 3/4" ball drain valve with brass hose barb, low-level inspection / immersion flange, and stamped stainless rating plate.

Build: `cd /tmp && /Users/devwaghela/bpyenv/bin/python assets/standard/hw_tank/build.py`

## Dimensions (metres in the file)
| part | 300 L variant | 500 L variant | source |
|---|---|---|---|
| jacket diameter | Ø620 mm (R = 0.310 m) | Ø750 mm (R = 0.375 m) | Daikin Altherma EKHWS300D (Ø600 mm), Viessmann Vitocell (Ø660 mm / Ø790 mm), Racold commercial HP tanks |
| total height (floor to top boss) | 1,640 mm (1.640 m) | 1,740 mm (1.740 m) | Standard domestic/commercial utility heights to clear 2.1 m basement/plant room ceiling |
| leg height | 100 mm (0.100 m) | 100 mm (0.100 m) | 3 fabricated channel legs with rubber isolator footpads and M12 floor anchor holes |
| hot water outlet | 1" BSP male stainless nozzle (top apex) | 1-1/4" BSP male stainless nozzle | Vertical departure for thermosiphon efficiency |
| cold water inlet | 1" BSP male brass nozzle (bottom bead + 110 mm) | 1-1/4" BSP male brass nozzle | Low-velocity internal stratification baffle |
| hot water return | 1" BSP male brass nozzle (mid-upper shell) | 1-1/4" BSP male brass nozzle | Recirculation loop return |
| T&P relief valve | 3/4" BSP brass safety relief (top cap) | 3/4" BSP brass safety relief | Set to 6 bar / 95 °C with downward copper blow-down pipe |
| drain valve | 3/4" brass full-bore ball valve + hose barb | 3/4" brass full-bore ball valve + hose barb | Low-point drainage at bottom bead |

Bounds:
- 300 L: 0.720 x 0.690 x 1.760 m
- 500 L: 0.850 x 0.820 x 1.860 m

## Variants
- `hw_tank__L300`: 300 Litre residential / light-commercial storage cylinder.
- `hw_tank__L500`: 500 Litre commercial storage cylinder.

## Origin, orientation, ports
- **Origin:** Bottom centre on floor `(0, 0, 0)` per variant.
- **Front:** Facing `-Y` (dial gauge, AVITOR wordmark, red banner facing camera).
- **Ports (departure local -Z):**
  - `PORT_hw_supply_1`: Top vertical discharge `(0, 0, z_top_apex + 0.12)`, local -Z pointing `+Z` (up).
  - `PORT_hw_return_1`: Recirculation loop nozzle at azimuth 75°, local -Z pointing radially outward.
  - `PORT_cold_in_1`: Cold mains feed nozzle at azimuth 75°, local -Z pointing radially outward.
  - `PORT_drain_1`: Ball valve hose barb discharge, local -Z pointing `-Z` (downwards).
  - `PORT_drain_2`: T&P safety discharge pipe, local -Z pointing `-Z` (downwards).

## Materials
- Outer jacket: `powder_coat` (light warm grey `#E6E6DF`, rough 0.40)
- End caps & bases: `powder_coat_dark` (`#2B2C2D`, rough 0.35)
- Red band: `tank_red_coat` (`#B5121B`, rough 0.36)
- Dial gauge: `stainless` casing, `chrome` bezel, `glass` lens, `face` dial, `ink` / `ink_red` needle & scales
- Pipe fittings: `brass`, `stainless`, `copper`
- Isolation pads: `rubber` (`#1A1A1A`)
- Rating plate: `stainless` with etched `ink`

## Stats
- Triangles: ~34k per variant.
- Memory/Texture: Decal wordmark 1400x343 PNG, vector graphics for dial.

## Sources
- Daikin Altherma domestic hot water cylinder (EKHWS-D series technical data: 300 L Ø600 x 1600 mm, 500 L Ø790 x 1750 mm) — https://www.daikin.eu
- Viessmann Vitocell 100-V domestic hot water storage technical specification (300 L / 500 L dimensions) — https://www.viessmann.co.uk
- Racold Commercial Heat Pump Storage Cylinders catalog (300 L / 500 L PUF insulated tanks) — https://www.racold.com

