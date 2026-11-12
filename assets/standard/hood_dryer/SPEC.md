# hood_dryer · v1 (12 Nov 2026)

Professional standing salon hair processor and ionic bonnet dryer. Asset #39 in the AVITOR Standard Kit (Tier 4: Salon / Spa / Gym pack).

Build: `cd /tmp && /Users/devwaghela/bpyenv/bin/python "/Users/devwaghela/JIVO DESK/Claude-code-Cloud/assets/standard/hood_dryer/build.py"`

## Real Dimensions & Sources
| component | specification | dimensions (W x D x H) | source |
|---|---|---|---|
| standing unit envelope | Mobile salon bonnet dryer / processor | 526–564 x 583–626 x 1638–1720 mm | Takara Belmont Rollerball F / Wella Climazon / REM UK |
| castor base | 5-star mobile salon pedestal with twin castors | Ø640–650 mm base x 80 mm hub | Salon equipment ergonomic standards |
| telescopic mast | Height-adjustable chrome/graphite column (400 mm travel) | Ø50 mm lower tube x 850 mm, Ø38 mm piston | Commercial salon hydraulic/telescopic specs |
| classic bonnet hood | Double-wall air circulation dome with smoked visor | Ø370 x 380 mm dome, 180 mm visor drop | REM UK Salon Hair Dryer Specifications |
| infrared heat ring | 5-arm radiating quartz element accelerator | Ø520 mm circular array, 180 mm reflector elements | Takara Belmont Rollerball infrared color processor |
| articulated wall arm | Pantograph counterbalanced wall-mounting arm | 360 x 850–1600 x 570 mm reach | Commercial salon wall-bracket architectural standards |

## Bounds & Stats
- `STD_hood_dryer__classic_bonnet`: 526.5 x 582.6 x 1720.0 mm, **6,360 tris**
- `STD_hood_dryer__modern_infrared`: 563.7 x 626.1 x 1638.3 mm, **8,672 tris**
- `STD_hood_dryer__wall_mounted`: 360.0 x 1059.6 x 570.0 mm, **3,924 tris**
- Total combined triangles across all 3 variants: **18,956 tris** (Well within secondary asset budget ≤ 80,000 tris).
- Cycles 720p frame render time (Apple M-series CPU, 48 samples): **~9.1 s / frame** (Total 3-view contact sheet 27.31 s).

## Variants
1. `classic_bonnet`:
   - Mobile 5-star caster base in durable satin black nylon with twin hooded salon caster wheels.
   - Telescopic polished chrome column mast (Ø50 mm lower tube, Ø38 mm inner piston) with ergonomic fluted locking knob (1350–1750 mm operating height range).
   - Molded glossy white ABS bonnet dome with top intake louvre grille.
   - Smoked transparent acrylic swivel visor with chrome pivot caps.
   - Rear control console featuring dual analogue rotary dials (60-minute timer and multi-setting temperature thermostat) and red LED power pilot lamp.
   - Flexible black power cord drop to floor level.
2. `modern_infrared`:
   - Mobile 5-star base and telescoping column finished in architectural matte graphite powder coat.
   - Central rotary knuckle supporting a circular halo processor hub.
   - 5 radiating pivoting heat reflector arms in matte dark graphite, each housing an amber glowing quartz glass infrared heating tube.
   - Upward-angled digital touch console featuring LED segmented parameter display window and tactile membrane buttons (Time, Temp, Fan, Zone).
3. `wall_mounted`:
   - Heavy-duty wall mounting backplate with dual swivel hinges for 180° radial room sweep.
   - Articulated pantograph counterbalanced double-tube scissor arm with internal gas strut mechanism in crisp epoxy white.
   - Swivel dome bonnet in pristine white ABS with brushed aluminum perimeter trim band and front smoked visor.
   - Integrated push-button control keypad located directly on the front hood brow for easy seated technician operation.

## Origin & Orientation
- **Origin:** (0, 0, 0) at floor centre. Front faces `-Y` (bonnet opening, infrared array, and user controls face `-Y`).
- **Ports:**
   - `PORT_power_1`: Electrical connection point located at the base or wall mounting plate.

## Materials
- Shell & Housing: `hood_abs_white` (#F2F2EF, rough 0.25), `graphite_matte_chassis` (#27292B, rough 0.40), `plastic_dark_base` (#161617, rough 0.45), `steel_white_epoxy` (#EEEEEC)
- Visor & Optics: `acrylic_smoked_visor` (trans 0.85, ior 1.49, rough 0.04)
- Metals & Mechanisms: `chrome` (metal 1.0, rough 0.05), `stainless` (metal 1.0, rough 0.18), `aluminum_satin` (#B6B9BC, metal 0.9, rough 0.28)
- Heating & Controls: `led_infrared_glow` (amber glow, emis 14.0), `digital_display_screen` (deep black glass), `pilot_lamp_red` (emis 8.0)
- Mobility: `rubber_castor_tread` (rough 0.75)

## Sources
- Takara Belmont Rollerball F Multi-Zone Infrared Processor — https://www.takarabelmont.com/salon/rollerball-f/
- Wella Professionals Climazon 2 Salon Hair Processor Technical Manual — https://www.wella.com
- REM UK Salon Hair Dryers & Processors (Aero / Elite / Paragon) — https://www.rem.co.uk
- Olymp Haircraft (Master Hair Steamer & Infrared Processor Specs) — https://www.olymp.de
