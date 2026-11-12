# wash_bay · v1 (12 Nov 2026)

Industrial plant washdown stations, trench grating modules, and effluent oil/water separator sumps. Asset #62 in the AVITOR Standard Kit (Film 04: Factory Pack).

Build: `cd /tmp && /Users/devwaghela/bpyenv/bin/python "/Users/devwaghela/JIVO DESK/Claude-code-Cloud/assets/standard/wash_bay/build.py"`

## Real Dimensions & Sources
| component | specification | dimensions (W x D x H) | source |
|---|---|---|---|
| retractable hose reel wall | Spring-driven auto-retract 304 SS reel + foam station | 1800.0 x 700.0 x 2150.0 mm (drum Ø480 x 220 mm) | Coxreels SH Series / Hannay Reels |
| stainless trench grating bay | 3.0 x 2.2 m concrete wash pad with central trench | 3000.0 x 2440.0 x 1595.0 mm (trench W: 300 mm) | ACO Drain / Slot Drain Systems / Blücher |
| oil/water separator sump | Industrial effluent pretreatment sump pit | 2800.0 x 1400.0 x 1625.0 mm | Highland Tank Oil/Water Separators / ParkUSA |
| washdown spray nozzle | Heavy brass trigger shutoff gun with bumper | 3/4" NPT, flow 25–40 L/min at 4–6 bar | Strahman / SuperKlean Industrial Spray Nozzles |
| steam/water mixing unit | Dual-valve bronze/brass mixing station | Mixed water up to 90°C with dial thermometer | Armstrong International / DynaFluid Mixers |

## Bounds & Stats
- `STD_wash_bay__retractable_hose_reel_wall`: 1800.0 x 700.0 x 2150.0 mm, **6,252 tris**
- `STD_wash_bay__stainless_trench_grating_bay`: 3000.0 x 2440.0 x 1595.0 mm, **15,620 tris**
- `STD_wash_bay__oil_water_separator_sump`: 2800.0 x 1400.0 x 1625.0 mm, **4,996 tris**
- Total combined triangles across all 3 variants: **26,868 tris** (Well within secondary asset budget ≤ 80,000 tris).
- Cycles 720p frame render time (Apple M-series CPU, 48 samples): **~9.3 s / frame** (Total 3-view contact sheet 28.04 s).

## Variants
1. `retractable_hose_reel_wall`:
   - Sanitary white tiled back wall substrate (`sanitary_wall_tile_white`) and concrete floor slab.
   - Heavy 304 stainless steel spring-driven hose reel drum (`stainless_hose_reel_drum`, Ø480 x 220 mm) with wall bracket and four-roller guide arm.
   - 20 m of 3/4" heavy-duty blue food-grade washdown water hose (`hose_foodgrade_washdown_blue`) on drum with draped payout loop.
   - Heavy brass washdown spray gun (`brass_washdown_nozzle`) with thick rubber protective bumper grip and rear trigger lever.
   - Wall-mounted chemical foam inductor station with clear suction lines and dual 25L HDPE chemical jugs (Caustic detergent in blue HDPE & Sanitizer in translucent white HDPE).
   - Water supply manifold with isolation valves, pressure regulator, and dial pressure gauge.
2. `stainless_trench_grating_bay`:
   - 3.0 x 2.2 m textured concrete washdown floor pad (`concrete_washpad_epoxy`) with raised perimeter containment curb.
   - Central full-length trench drain with 4 modular sections of heavy-duty anti-slip serrated 304 stainless bar grating (`stainless_bar_grating`).
   - Removable perforated stainless sediment strainer basket with lifting handle.
   - 4 heavy tubular steel safety bollards (Ø140 x 1000 mm) in safety yellow (`safety_yellow_bollard`) with black hazard stripes.
   - Wall-mounted bronze water/steam mixing station with cold water (blue wheel) and steam (red wheel) globe valves, dial thermometer, and curved hose hanger saddle.
3. `oil_water_separator_sump`:
   - 2800 x 1400 x 1625 mm industrial effluent pretreatment sump pit.
   - 3 heavy cast iron chequerplate access manhole covers (`cast_iron_chequerplate`) with flush lifting handles.
   - Standard 200L / 55-gallon steel oil collection drum in industrial blue (`steel_drum_oil_blue`) with top bungs and skimming drain pipe.
   - Submersible sump pump vertical discharge riser pipe with non-return check valve.
   - Stainless NEMA 4X pump controller box on pedestal post with red high-level liquid alarm strobe beacon (`alarm_strobe_red`).

## Origin & Orientation
- **Origin:** (0, 0, 0) at floor level against back wall / pad center. Front faces `-Y`.

## Materials
- Equipment: `hose_foodgrade_washdown_blue` (#1565C0, rough 0.35), `brass_washdown_nozzle` (#D0A84D, metal 1.0, rough 0.22), `rubber_nozzle_bumper` (#161718, rough 0.60), `stainless_hose_reel_drum` (#D2D6DA, metal 1.0)
- Structural & Concrete: `concrete_washpad_epoxy` (#6E7378, rough 0.55), `sanitary_wall_tile_white` (#E8EBEF, coat 0.6), `stainless_bar_grating` (#BAC0C6, metal 0.98), `safety_yellow_bollard` (#F2B400)
- Containers & Sump: `plastic_hdpe_detergent_blue` (#0288D1), `plastic_hdpe_translucent_white` (trans 0.65), `cast_iron_chequerplate` (#303337, metal 0.8), `steel_drum_oil_blue` (#154378), `alarm_strobe_red` (emis 18.0)

## Sources
- Coxreels SH Series Spring Driven Hose Reels — https://www.coxreels.com
- ACO Industrial Drainage & Trench Grating Systems — https://www.aco-drain.com
- Highland Tank Oil/Water Separators Design Manual — https://www.highlandtank.com
- Strahman Valves Washdown Equipment Catalog — https://www.strahmanvalves.com
- OSHA 1910.22: General Requirements — Walking-Working Surfaces
