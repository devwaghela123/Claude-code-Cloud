# backwash_unit · v1 (12 Nov 2026)

Professional salon backwash shampoo unit (reclining client armchair + tilting ceramic wash basin + plumbing pedestal column). Asset #34 in the AVITOR Standard Kit (Tier 4: Salon / Spa / Gym pack).

Build: `cd /tmp && /Users/devwaghela/bpyenv/bin/python "/Users/devwaghela/JIVO DESK/Claude-code-Cloud/assets/standard/backwash_unit/build.py"`

## Real Dimensions & Sources
| component | specification | dimensions (L x W x H) | source |
|---|---|---|---|
| overall unit envelope | Complete shampoo backwash station | 1100–1424 x 640–685 x 950–1074 mm | Takara Belmont Yume / NRS / Maletti Backwash Specifications |
| ceramic wash basin | Ergonomic deep tilting shampoo bowl | 540–550 x 520–530 x 180–190 mm (rim at Z = 950 mm) | European standard salon basin dimensions (EN 14688) |
| neck cutout scoop | Ergonomic cervical spine support notch | 210–240 mm wide x 75–80 mm dip with silicone cushion | Ergonomic shampoo bowl neck notch standards |
| armchair seat | Client seating height and depth | 500–520 x 460–480 x 110 mm at Z = 450 mm | Commercial salon seating ergonomic guidelines |
| backrest recline | Fixed or motorized ergonomic recline angle | 118° (manual) to 125° (motorized full lay-down) | Takara Belmont Yume fully reclined shampoo lounge |
| motorized legrest | Synchronized fold-out ottoman extension | 500 x 360 x 90 mm inclined at 25° forward to Y = -0.780 m | Luxury spa wash lounge kinematic specs |

## Bounds & Stats
- `STD_backwash_unit__professional`: 640.0 x 1100.0 x 1069.0 mm, **8,132 tris**
- `STD_backwash_unit__scandinavian`: 685.0 x 1180.0 x 1069.0 mm, **6,772 tris**
- `STD_backwash_unit__motorized_spa`: 655.0 x 1423.8 x 1074.0 mm, **8,988 tris**
- Total combined triangles across all 3 variants: **23,892 tris** (Well within secondary asset budget ≤ 80,000 tris).
- Cycles 720p frame render time (Apple M-series CPU, 48 samples): **~9.5 s / frame** (Total 3-view contact sheet 28.12 s).

## Variants
1. `professional`:
   - Deep matte black glazed ceramic basin (`ceramic_black_matte`) with front neck scoop cutout.
   - Accordion rubber tilt mechanism bellows boot.
   - Chrome single-lever ceramic disc mixer tap and pull-out shower wand with anti-kink flexible hose.
   - Stainless steel perforated hair trap basket and drain flange.
   - Moulded black silicone neck cushion (`silicone_neck_black`).
   - High-durability black salon vinyl armchair (`vinyl_black_salon`) with structural steel side panels and padded arm bolsters.
   - Matte black rear plumbing shroud with rear maintenance louvered door.
2. `scandinavian`:
   - Pure white high-gloss ceramic basin (`ceramic_white_gloss`).
   - Light grey silicone ergonomic neck rest (`silicone_neck_grey`).
   - Brushed nickel fixtures (monobloc single-lever mixer tap and pull-out spray nozzle).
   - Natural light oak vertical wood side panelling (`natural_oak_scandi`) cladding the entire flanks of the armchair and pedestal.
   - Solid natural oak armrest caps with soft bevels.
   - Cream / warm ivory marine vinyl upholstery (`vinyl_cream_scandi`).
   - Warm white composite pedestal shroud.
3. `motorized_spa`:
   - Full lay-down motorized reclining shampoo lounge with synchronized fold-out legrest in dark graphite vinyl (`vinyl_graphite_spa`).
   - Motorized scissor actuator struts underneath legrest.
   - Piano-black gloss ceramic basin (`ceramic_black_gloss`) with integrated chromotherapy cyan LED light ring (`emis=(0.15, 0.85, 1.0)`).
   - Dark gunmetal chrome luxury mixer tap and pull-out hand shower wand.
   - Stylist-side armrest control keypad plate with 4 micro-pushbuttons (Auto, Return, Leg Up, Leg Down) and pilot cyan status LED.

## Origin, Orientation & Ports
- **Origin:** (0, 0, 0) at floor centre. Front faces `-Y` (client sits facing `-Y`, head reclined back into wash basin at `+Y`).
- **Ports:**
  - `PORT_hw_supply_1`: Hot water domestic supply inlet empty `(0.080, 0.490, 0.120)`, local -Z along pipe departure.
  - `PORT_drain_1`: Gravity waste drain outlet empty `(0.000, 0.360, 0.080)`, local -Z pointing `-Z` down.
  - `PORT_power_1`: Electrical supply port for motorized actuators and chromotherapy lighting (on `motorized_spa`).

## Materials
- Ceramics: `ceramic_black_matte` (#18191B, rough 0.34, coat 0.25), `ceramic_white_gloss` (#F7F7F4, rough 0.08, coat 1.0), `ceramic_black_gloss` (#0B0C0E, rough 0.05, coat 1.0)
- Upholstery: `vinyl_black_salon` (#151617, rough 0.40), `vinyl_cream_scandi` (#ECE7DB, rough 0.36), `vinyl_graphite_spa` (#242629, rough 0.38)
- Wood: `natural_oak_scandi` (#9E7E56, rough 0.45, noise 0.08, bump 0.05)
- Metals & Fixtures: `chrome`, `nickel_brushed` (#B2B4B6, metal 1.0, rough 0.26), `dark_chrome_spa` (#424448, metal 1.0, rough 0.12), `stainless`, `steel_black_matte`
- Lighting: `led_chromotherapy` (cyan/aquamarine 485nm, emis 10.0)
- Cushioning & Rubber: `silicone_neck_black` (#1C1D1F), `silicone_neck_grey` (#A4A6AC), `rubber_bellows_black` (#121213)

## Sources
- Takara Belmont Yume Series Technical Manual & Architectural CAD Planning Guide — https://www.takarabelmont.com
- Maletti Group Spa & Salon Wash Units Catalog (Alu Wash / Skywash specs) — https://www.maletti.it
- Gamma & Bross Wash Stations Dimensions & Ergonomic Clearance Standards — https://www.gammabross.com
- EN 14688: Sanitary appliances - Wash basins - Functional requirements and test methods.
