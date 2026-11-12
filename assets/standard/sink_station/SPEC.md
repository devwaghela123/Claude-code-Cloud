# sink_station · v1 (12 Nov 2026)

Commercial pot wash, food preparation, and mobile soaking sink stations. Asset #52 in the AVITOR Standard Kit (Commercial Kitchen pack).

Build: `cd /tmp && /Users/devwaghela/bpyenv/bin/python "/Users/devwaghela/JIVO DESK/Claude-code-Cloud/assets/standard/sink_station/build.py"`

## Real Dimensions & Sources
| component | specification | dimensions (W x D x H) | source |
|---|---|---|---|
| triple pot wash station | 3-compartment deep pot-washing sink & double drainboards | 2425 x 758 x 1995 mm (working height 900 mm) | Advance Tabco 9-83-60 / Eagle Group Spec |
| prep wash station | Double-bowl prep sink with sliding cutting board & dip well | 2125 x 758 x 1240 mm (working height 900 mm) | John Boos PB-DIS-2-2D / Advance Tabco K-700 |
| mobile soak tank | Deep mobile soaking vat on locking casters | 1266 x 800 x 896 mm | Advance Tabco D-24-36 / IMC Teddy Mobile Vat |
| pot wash bowls | Deep 14-gauge coved sanitary wash/rinse/sanitize bowls | 600 x 600 x 380 mm each (3 compartments) | FDA Food Code / NSF Standard 2 Pot Wash |
| prep bowls | Seamless double prep bowls with sliding ledge | 500 x 500 x 300 mm each | NSF Food Preparation Sanitation Standards |
| pre-rinse & pot filler | Commercial spring gooseneck spray with add-on swing spout | 240 x 300 x 950 mm (Z = 1.05 to 2.00 m) | T&S Brass B-0133-AD / Fisher Commercial |
| sliding cutting board | Heavy-duty NSF high-density polyethylene cutting board | 500 x 540 x 25 mm with perimeter juice groove | San Jamar Saf-T-Zone / NSF Certified HDPE |
| knife sanitizing well | Heated water dip well with overflow standpipe | 180 x 250 x 240 mm | Edlund KSR-18 / San Jamar Knife Sanitizer |
| soak basket | Heavy-duty perforated stainless lift-out basket with draining hooks | 980 x 520 x 480 mm | Commercial Soak Vat Mesh Basket Standards |

## Bounds & Stats
- `STD_sink_station__triple_pot_wash`: 2425.0 x 757.5 x 1995.0 mm, **13,252 tris**
- `STD_sink_station__prep_wash_station`: 2125.0 x 757.5 x 1240.0 mm, **8,992 tris**
- `STD_sink_station__mobile_soak_tank`: 1266.0 x 800.0 x 895.8 mm, **8,452 tris**
- Total combined triangles across all 3 variants: **30,696 tris** (Strictly within secondary asset budget ≤ 80,000 tris).
- Cycles 720p frame render time (Apple M-series CPU, 48 samples): **~30 s / frame** (Total 3-view contact sheet 90.69 s).
- Blend file size: **164 KB** (Compressed, well below 25 MB limit).
- GLB file size: **671 KB**.

## Variants
1. `triple_pot_wash`:
   - 3-compartment heavy-duty 14-gauge 304 satin brushed stainless steel pot washing sink (each bowl 600x600x380 mm deep) with coved sanitary corners, configured for standard Wash-Rinse-Sanitize 3-sink decontamination workflow.
   - Left and right 300 mm drainboards embossed with drainage slope ribs leading directly into the basins.
   - 6 heavy stainless tubular legs (Ø42 mm) with welded cross-bracing rails spanning front-to-back and side-to-side, resting on adjustable flanged stainless bullet feet.
   - 250 mm high full-width backsplash with 45° return lip and tile bevel.
   - Under-sink rotary lever-handle twist waste valves with overflow tubes under each compartment, permitting hands-free draining of boiling pot-soaking water.
   - Heavy-duty deck/splash-mounted commercial pre-rinse unit with 200 mm center mixing faucet (red and blue 4-arm index handles), 700 mm vertical chrome riser, wall stabilizing bracket, heavy spring gooseneck arch, flexible spray hose, high-pressure spray valve with rubber protective bumper ring, and an add-on 300 mm swing pot-filler spout.

2. `prep_wash_station`:
   - Food preparation double-bowl wash sink (two 500x500x300 mm deep seamless stainless bowls) with 600 mm right-side food prep and staging drainboard.
   - Integrated full-length stainless slide track guide rails supporting a removable 25 mm thick NSF white high-density polyethylene (HDPE) sliding cutting board with juice grooves that glides seamlessly across both wash bowls.
   - Integrated knife sanitizing dip well (loc X = 0.82) with 4-knife perforated stainless insert rack, dedicated water fill spigot, and continuous overflow standpipe.
   - Splash-mounted commercial 2-handle gooseneck swing spout faucet (reach 280 mm, height 300 mm) centered between the two prep bowls.
   - Undercounter heavy full-width stainless storage shelf equipped with intermediate pan storage rails for standard full-size sheet pans (18x26") and food storage containers.
   - 4 stainless tubular legs with adjustable bullet feet.

3. `mobile_soak_tank`:
   - Deep mobile soaking vat on locking casters designed for soaking carbonized pots, hotel pans, roasting tins, and commercial range hood baffle filters in heated degreasing solutions.
   - Double-walled insulated 304 stainless vat tank (1100 x 650 x 680 mm) with reinforced bullnose rim.
   - Hinged split insulated lid with full-width stainless piano hinge and recessed flush lift handle.
   - Heavy perforated stainless lift-out basket with dual tubular lift handles and side hook brackets that hang on the vat rim for hands-free drainage above the solution level.
   - Mobility system: 4 heavy-duty commercial 125 mm polyurethane non-marking red swivel casters with dual foot-operated total-lock pedal brakes.
   - Ergonomic tubular push handles on both ends with rubber comfort grips.
   - Heated circulation valve connection with side pump enclosure and sanitary triclover fittings, plus front bottom 1-1/2" brass drain ball valve with bright yellow safety vinyl lever handle.

## Origin & Orientation
- **Origin:** (0, 0, 0) at floor centre.
- **Orientation:** Front faces `-Y` (worker stands at `-Y` facing sink bowls).
- **Utility Ports:**
  - `PORT_water_hot_1`: Commercial hot water supply inlet (faucet mixing valve).
  - `PORT_water_cold_1`: Commercial cold water supply inlet (faucet mixing valve).
  - `PORT_drain_1`, `PORT_drain_2`, `PORT_drain_3`: Gravity wastewater drain connections for each sink bowl.
  - `PORT_drain_well`: Overflow wastewater drain for knife sanitizing well.
  - `PORT_circulation_feed_1`, `PORT_circulation_return_1`: External hydronic/electrical circulation heating ports (mobile soak tank).

## Materials
- Metals: `stainless_commercial_304` (#D0D4D8, metal 1.0, rough 0.18), `steel_brushed` (#B4B8BC, metal 0.95, rough 0.24), `chrome` (metal 1.0, rough 0.05), `brass`, `copper`.
- Synthetics & Polymers: `hdpe_board_white` (#E6E8EA NSF-certified HDPE), `polyurethane_caster_red` (#B71C1C caster tread), `rubber_grip_black` (#151617), `ball_valve_yellow` (#FBC02D safety vinyl lever).
- Visual Indices: `index_hot_red` (#D32F2F), `index_cold_blue` (#1976D2).

## Sources
- Advance Tabco Commercial Sinks & Spec-Line Fabricated Warewashing — https://www.advancetabco.com
- Eagle Group 3-Compartment Pot Sinks & Food Prep Stations — https://www.eaglegrp.com
- John Boos Commercial Stainless Sinks & NSF Poly Tops — https://www.johnboos.com
- T&S Brass Commercial Pre-Rinse & Faucet Systems — https://www.tsbrass.com
- FDA Food Code: Chapter 4 — Equipment, Utensils, and Linens (Manual Warewashing Equipment Requirements).
