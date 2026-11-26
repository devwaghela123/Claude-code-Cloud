# treadmill · v1 (12 Nov 2026)

Commercial gym cardio treadmill. Asset #45 in the AVITOR Standard Kit (Tier 4: Salon / Spa / Gym pack).

Build: `cd /tmp && /Users/devwaghela/bpyenv/bin/python "/Users/devwaghela/JIVO DESK/Claude-code-Cloud/assets/standard/treadmill/build.py"`

## Real Dimensions & Sources
| component | specification | dimensions (W x D x H) | source |
|---|---|---|---|
| curved slat-belt treadmill | Non-motorized curved self-powered runner | 920 x 2059 x 1594 mm | Woodway Curve / AssaultRunner Pro |
| luxury club motorized | Commercial running machine with 22" screen | 920 x 2100 x 1685 mm | Technogym Artis Run / Skillmill |
| compact boutique studio | Low-profile studio treadmill | 820 x 1960 x 1255 mm | Matrix Fitness / Life Fitness Integrity Series |
| running surface envelope | Commercial belt running area | 540 x 1520–1620 mm, step-up H: 180–230 mm | ASTM F2115 Commercial Treadmill Safety Standards |
| curved deck curve | Concave ergonomic slat-belt curve | 480 mm wide x 1700 mm arc length | Woodway Biomechanical Curved Treadmill patents |
| 22" live display | Full HD capacitive touchscreen console | 540 x 340 mm widescreen monitor, 28° tilt | Technogym Live HD Console Specifications |
| motor hood cowling | Front ABS drive motor enclosure | 860 x 420 x 240 mm with cooling intake louvres | Commercial fitness equipment engineering |

## Bounds & Stats
- `STD_treadmill__performance_curve`: 920.0 x 2059.0 x 1594.2 mm, **8,896 tris**
- `STD_treadmill__luxury_club`: 920.0 x 2100.0 x 1684.6 mm, **4,140 tris**
- `STD_treadmill__compact_boutique`: 820.0 x 1960.0 x 1255.0 mm, **2,308 tris**
- Total combined triangles across all 3 variants: **15,344 tris** (Well within secondary asset budget ≤ 80,000 tris).
- Cycles 720p frame render time (Apple M-series CPU, 48 samples): **~29.6 s / frame** (Total 3-view contact sheet 88.89 s).

## Variants
1. `performance_curve`:
   - Non-motorized concave curved running deck with 24 interlocking vulcanized rubber slats (`rubber_tread_slats`) modeled along an ergonomic parabolic trajectory.
   - Heavy cast side chassis girders (`chassis_matte_black`) with aluminum step-off landing treads and 4 heavy rubber leveling feet.
   - Dual front and rear heavy idler rollers (Ø120 mm).
   - Tubular side safety handrails and angled upright stanchions rising to a multi-grip bullhorn push crossbar with vertical climbing horns.
   - Angled digital telemetry console head with LCD data screen (displaying speed, pace, wattage, and elapsed time).
   - Rear aluminum transport lift handle.
2. `luxury_club`:
   - High-end commercial motorized running machine on a structural steel sub-frame with extruded aluminum side foot rails (`aluminum_extruded_rail`).
   - Commercial multi-ply diamond-weave textured running belt (`running_belt_textured`, 540 x 1620 mm).
   - Aerodynamic front motor hood cowling in dark graphite ABS with ventilation cooling slots.
   - Sweeping aerodynamic upright support pillars in matte graphite with continuous side handrails.
   - Massive 22" HD glass interactive live touchscreen display monitor (`screen_active_ui`) angled at 28° towards the runner.
   - Central heart rate grip bar with stainless steel pulse contact plates and red magnetic safety emergency stop clip.
   - Dual integrated water bottle and device caddies.
3. `compact_boutique`:
   - Minimalist studio running machine in monochrome architectural graphite (`chassis_matte_graphite`).
   - Ultra-low step-up height deck (150 mm) with slim running belt and black anodized foot rails.
   - Low-profile upright oval masts rising to a horizontal console bridge.
   - Flush digital amber LED matrix telemetry display strip (`led_matrix_display`) with capacitive touch buttons and emergency stop disc.

## Origin & Orientation
- **Origin:** (0, 0, 0) at floor centre. Front faces `-Y` (runner faces `-Y` towards console, running belt extends rearward to `+Y`).
- **Ports:**
   - `PORT_power_1`: Electrical service connection port located at lower front motor housing `(0, -0.980, 0.080)`.

## Materials
- Metals & Frame: `chassis_matte_black` (#18191B, rough 0.42), `chassis_matte_graphite` (#25272A, rough 0.38), `aluminum_extruded_rail` (#BFC2C6, metal 0.9, rough 0.28), `stainless`, `chrome`
- Treads & Grips: `rubber_tread_slats` (#121213, rough 0.75), `running_belt_textured` (#1A1B1C, rough 0.65), `handrail_rubber_grip` (#0F1011, rough 0.70)
- Displays & Electronics: `touchscreen_22in_glass` (#08090A), `screen_active_ui` (emis 12.0), `led_matrix_display` (amber LED, emis 10.0), `safety_estop_red`

## Sources
- Woodway Curve Non-Motorized Treadmill Specifications — https://www.woodway.com
- Technogym Artis Run & Skillmill Technical Manuals — https://www.technogym.com
- Life Fitness Commercial Elevation Series Treadmills — https://www.lifefitness.com
- ASTM F2115 Standard Specification for Motorized Treadmills
