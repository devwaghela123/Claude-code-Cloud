# commercial_dishwasher · v1 (12 Nov 2026)

Commercial pass-through, flight conveyor, and undercounter dishwashing systems with heat pump booster pre-heat feed integration. Asset #51 in the AVITOR Standard Kit (Commercial Kitchen pack).

Build: `cd /tmp && /Users/devwaghela/bpyenv/bin/python "/Users/devwaghela/JIVO DESK/Claude-code-Cloud/assets/standard/commercial_dishwasher/build.py"`

## Real Dimensions & Sources
| component | specification | dimensions (W x D x H) | source |
|---|---|---|---|
| pass-through hood station | Hood dishwasher with scrap sink & clean sorting table | 2163 x 852 x 1901 mm (overall) | Hobart AM15 / Winterhalter PT-M |
| hood-type machine | Double-skin insulated pass-through hood unit | 650 x 740 x 1480 mm (hood closed) | Hobart AM15 Technical Data Sheet |
| flight type conveyor | Continuous 3-chamber rack conveyor tunnel washer | 2560 x 907 x 1770 mm | Hobart FT1000 / Meiko M-iQ Conveyor |
| undercounter bar washer | High-performance under-counter commercial washer | 770 x 657 x 850 mm (with canisters) | Meiko UPster U 500 / Hobart Ecomax |
| commercial dish rack | Standard NSF 500x500 mm polypropylene pegged rack | 500 x 500 x 100 mm | Cambro Camrack / Vollrath Warewashing |
| scrap pre-rinse unit | Deck-mounted spring gooseneck spray valve assembly | 180 x 280 x 950 mm (Z = 0.90 to 1.85 m) | T&S Brass B-0133 Commercial Pre-Rinse |
| chemical dosing station | 5-litre HDPE canisters with clear suction lances | 140 x 180 x 300 mm each | Ecolab Apex Commercial Warewash Dosing |

## System Integration Contract: "Pre-Heat Only, Never Sanitising Rinse"
> [!IMPORTANT]
> In accordance with the AVITOR standard thermodynamic architecture:
> - The AVITOR central heat pump hydronic circuit supplies tempered hot water at **55–60°C** directly into the dishwasher's booster / pre-heat inlet manifold (`PORT_water_preheat_55C`).
> - The heat pump circuit **NEVER** supplies the 82°C sanitizing final rinse directly; institutional food safety codes (NSF/ANSI 3) mandate that the final 82°C (180°F) sanitizing rinse cycle is boosted locally by an internal or dedicated electric booster heating element.
> - All 3 variants feature thermal elastomeric insulated piping (`pipe_insulation_black`) with a distinct cyan AVITOR identification collar label (`label_preheat_feed_55C`) indicating the 55–60°C pre-heat feed connection.

## Bounds & Stats
- `STD_commercial_dishwasher__pass_through_hood`: 2162.5 x 852.0 x 1900.5 mm, **13,948 tris**
- `STD_commercial_dishwasher__flight_type_conveyor`: 2560.0 x 906.8 x 1770.0 mm, **15,516 tris**
- `STD_commercial_dishwasher__undercounter_bar`: 770.0 x 657.0 x 850.0 mm, **7,832 tris**
- Total combined triangles across all 3 variants: **37,296 tris** (Strictly within secondary asset budget ≤ 80,000 tris).
- Cycles 720p frame render time (Apple M-series CPU, 48 samples): **~11.5 s / frame** (Total 3-view contact sheet 34.77 s).
- Blend file size: **196 KB** (Compressed, well below 25 MB limit).
- GLB file size: **848 KB**.

## Variants
1. `pass_through_hood`:
   - Central pass-through hood dishwasher (Hobart AM15 style) in satin 304 stainless steel with double-skin insulated lift hood and full wrap-around tubular lifting handle spanning front and both sides.
   - Rear dual spring counterbalancing mechanism for smooth hood opening.
   - Internal rack guide rails holding standard 500x500 mm blue polypropylene dish rack with 25 plate support pegs.
   - Top electronic control fascia with digital wash temp (65°C), rinse temp (82°C), and cycle status lamp.
   - Left Entry Table (720 mm): Stainless scrap table with deep sink well (450x450x280 mm), removable perforated stainless scrap catch basket, lower undershelf, and deck-mounted heavy-duty pre-rinse unit with 650 mm riser column, overhead spring gooseneck, wall bracket, and squeeze trigger spray valve.
   - Right Exit Table (720 mm): Stainless clean dish sorting table with tubular rack glide rails, raised marine splash rim, end rack stop, and clean dish rack.
   - Lower cabinet base housing electric booster heater for 82°C sanitizing final rinse, connected to the rear insulated AVITOR 55-60°C pre-heat inlet pipe with cyan collar label.

2. `flight_type_conveyor`:
   - Continuous 3-zone conveyor tunnel dishwasher (Hobart FT1000 / Meiko M-iQ style) spanning 2.45 m on 6 adjustable flanged stainless legs.
   - Internal continuous conveyor rack drive track with 32 drive fingers/flight pegs moving dish racks through Pre-Wash, Power Wash, and Final Sanitizing Rinse chambers.
   - Front dual double-walled insulated inspection/clean-out doors with full-width tubular stainless handles and heat-resistant glass inspection viewing windows.
   - Entry and exit portal openings equipped with slitted flexible translucent blue PVC splash curtain strips (`pvc_splash_curtain`) to contain high-pressure spray.
   - Top steam extraction canopy with dual Ø200 mm exhaust spigots and heat recovery vapor condenser.
   - Modern angled digital wash telemetry console displaying live operational temperatures (Wash: 65°C, Rinse: 84°C, AVITOR Pre-Heat Feed: 58°C, and Green cycle status indicator).
   - Side-mounted peristaltic detergent and rinse-aid chemical dosing pumps with chrome drive heads.
   - Bottom rear pre-heat distribution manifold with insulated feed piping and dedicated electric final booster heater tank.

3. `undercounter_bar`:
   - Compact commercial under-counter glass and dish washer designed to fit beneath standard 900 mm bar counters (cabinet 600 x 600 x 800 mm on 4 adjustable stainless leveling feet).
   - Counterbalanced double-walled insulated pull-down door with recessed full-width flush stainless grip handle and heavy bottom pivot hinges.
   - Upper digital glass touch display with multi-color status ring indicator (Green ready) and dual digital temperature readouts (Wash 60°C / Rinse 82°C).
   - Internal wash chamber with 500x500 mm polypropylene glass rack, rotating upper and lower stainless wash/rinse arms with brass anti-clog spray nozzles.
   - Adjacent twin chemical dosing canisters (5-litre translucent white HDPE containers for detergent and rinse-aid) with red and blue caps, clear flexible suction tubing, and cabinet side entry grommets.
   - Rear insulated AVITOR 55-60°C pre-heat inlet pipe with cyan identification label collar feeding the internal auxiliary electric booster cylinder.

## Origin & Orientation
- **Origin:** (0, 0, 0) at floor centre.
- **Orientation:** Front faces `-Y` (operator stands at `-Y` facing equipment).
- **Utility Ports:**
  - `PORT_water_preheat_55C`: AVITOR heat pump 55-60°C pre-heat hot water inlet (labeled insulated pipe).
  - `PORT_drain_1`: Commercial gravity wastewater drain connection.
  - `PORT_power_1`: 3-phase commercial electrical supply connection for pump motors and auxiliary electric sanitizing booster.

## Materials
- Metals: `stainless_commercial_304` (#D0D4D8, metal 1.0, rough 0.18), `steel_brushed` (#B4B8BC, metal 0.95, rough 0.24), `chrome` (metal 1.0, rough 0.05), `brass`, `copper`.
- Insulation & Synthetics: `pipe_insulation_black` (#18191B, rough 0.65), `label_preheat_feed_55C` (#0288D1 emissive cyan), `pvc_splash_curtain` (translucent blue PVC), `dish_rack_polypropylene` (#1976D2), `hdpe_canister_white` (#E0E3E6 translucent HDPE), `pvc_tubing_clear`.
- Chemical & Status Indicators: `chemical_detergent_red` (#D32F2F), `chemical_rinse_blue` (#0288D1), `led_telemetry_cyan` (emissive cyan), `led_status_green` (emissive green), `digital_screen_glass` (#0A0C0E).

## Sources
- Hobart AM15 Door-Type Commercial Dishwasher Technical Specifications — https://www.hobartcorp.com
- Winterhalter PT Series Pass-Through Dishwashers — https://www.winterhalter.com
- Hobart FT1000 Flight-Type Dishwashing Systems — https://www.hobartcorp.com
- Meiko M-iQ Flight and Rack Type Dishwashers — https://www.meiko-global.com
- Meiko UPster U 500 Undercounter Commercial Dishwasher — https://www.meiko-global.com
- NSF/ANSI Standard 3: Commercial Warewashing Equipment (Sanitizing Rinse Standards).
