# meeting_table · v1 (12 Nov 2026)

Commercial meeting, boardroom, and modular training tables. Asset #83 in the AVITOR Standard Kit (Office & Facility Pack).

Build: `cd /tmp && /Users/devwaghela/bpyenv/bin/python "/Users/devwaghela/JIVO DESK/Claude-code-Cloud/assets/standard/meeting_table/build.py"`

## Real Dimensions & Sources
| component | specification | dimensions (W x D x H) | source |
|---|---|---|---|
| 12p boardroom boat table | American walnut boat-shape table with 12 leather chairs | 5020 x 2220 x 901 mm (table 4200 x 1400 x 750 mm) | Herman Miller Geiger / Knoll Studio |
| 4p round huddle table | Scandinavian oak round table with 4 tub chairs | 2210 x 2210 x 801 mm (table Ø1200 x 750 mm) | Muuto Linear / Hay AAC Meeting Table |
| modular flip training table | 3 nesting flip-top tables with ganging clips & castors | 4608 x 636 x 1231 mm (three 1500 x 600 mm tables) | Steelcase Verb / Herman Miller Everywhere |
| boat-shaped tabletop | 40 mm walnut slab with reverse knife-edge chamfer | 4200 x 1400 (mid) to 1100 (ends) x 40 mm | Executive Architectural Woodwork Standards |
| flip-up AV power module | Brushed aluminium flush-mount conference connectivity box | 300 x 140 x 120 mm, brush grommet slit | Extron Cable Cubby 1202 / Crestron |
| cantilever leather chair | Eames Soft Pad style chrome sled base conference chair | 560 x 580 x 880 mm, seat height 460 mm | Vitra Eames Aluminum Group EA 208 |
| tulip trumpet base | Cast iron / spun steel pedestal base with powder coat | Ø600 mm base disc tapering to Ø90 mm column | Saarinen Tulip Table Proportions |
| molded tub chair | Polypropylene ergonomic shell on splayed solid oak legs | 520 x 500 x 780 mm, seat height 465 mm | Hay About A Chair (AAC22) |
| flip-top mechanism | Die-cast aluminium dual-release nesting pivot hinge | 1500 x 600 mm top with 78° nesting flip | Steelcase Flip-Top Engineering Specifications |

## Bounds & Stats
- `STD_meeting_table__boardroom_boat_table_12p`: 5020.0 x 2220.0 x 901.0 mm, **25,084 tris**
- `STD_meeting_table__round_huddle_table_4p`: 2210.0 x 2210.0 x 800.9 mm, **9,040 tris**
- `STD_meeting_table__modular_flip_training_table`: 4608.0 x 636.3 x 1230.8 mm, **11,152 tris**
- Total combined triangles across all 3 variants: **45,276 tris** (Strictly within secondary asset budget ≤ 80,000 tris).
- Cycles 720p frame render time (Apple M-series CPU, 48 samples): **~21 s / frame** (Total 3-view contact sheet 64.50 s).
- Blend file size: **192 KB** (Compressed, well below 25 MB limit).
- GLB file size: **990 KB** (Well below 20 MB limit).

## Variants
1. `boardroom_boat_table_12p`:
   - 4.20 m executive boat-shaped boardroom conference table in American walnut (`walnut_american_rich`, #422A1D) with perimeter reverse knife-edge chamfer and structural steel under-apron.
   - 3 flush-mounted brushed aluminium flip-up power, HDMI, and USB-C connectivity boxes along the centerline.
   - Two faceted architectural pedestal bases in matte black steel with integrated vertical cable riser conduits.
   - 12 cantilever conference armchairs (Eames Soft Pad style) featuring continuous tubular chrome sled bases, horizontal-stitched black ribbed leather cushions, and leather arm pads.

2. `round_huddle_table_4p`:
   - Collaborative Ø1200 mm circular meeting table in Scandinavian blonde white oak (`oak_scandi_blonde`, #D0B89C) with reverse bevel edge.
   - Central flush black glass Qi inductive wireless phone charging pad (Ø100 mm) with glowing cyan LED indicator ring.
   - Heavy cast architectural black steel tulip trumpet pedestal base (Ø600 mm floor disc).
   - 4 organic tub chairs (Hay AAC style) with soft matte white polypropylene shells on splayed solid white oak dowel legs.

3. `modular_flip_training_table`:
   - Set of 3 nesting flip-top training conference tables (each 1500 x 600 x 740 mm) configured with quick-connect ganging clamps.
   - High-durability dry-erase white laminate worktops with cast black urethane impact bumper bullnose perimeter edges.
   - Dual quick-release black flip-release levers under the front edge.
   - Heavy cast aluminium pivot hinge brackets connecting the top to tubular steel T-legs with die-cast aluminium feet and dual-wheel locking urethane castors.
   - Full-width perforated sheet steel modesty panel.
   - Table 3 demonstrates the 78° vertical flip position for space-saving nested storage.

## Origin & Orientation
- **Origin:** (0, 0, 0) at floor centre.
- **Orientation:** Front faces `-Y`.

## Materials
- Woods: `walnut_american_rich` (#422A1D, rough 0.35), `oak_scandi_blonde` (#D0B89C, rough 0.38), `oak_stained_black` (#1C1D1E).
- Metals & Hardwares: `aluminium_brushed_table` (#C0C3C7, metal 0.9, rough 0.22), `chrome`, `metal_architectural_black` (#18191B), `steel_chassis_dark`.
- Upholstery & Polymers: `leather_ribbed_black` (#151617, rough 0.42), `polyprop_tub_shell` (#E8EAEC, rough 0.35), `urethane_bumper_black`, `castor_urethane_grey`.
- Surfaces & Technology: `laminate_dry_erase_white` (#F5F7FA, rough 0.12), `qi_charger_glass` (#0D0E10), `qi_led_indicator` (emissive cyan).

## Sources
- Herman Miller Geiger Executive Conference Table Specifications — https://www.hermanmiller.com
- Steelcase Verb Active Learning & Flip-Top Table Systems — https://www.steelcase.com
- Vitra Eames Aluminum Group EA 208 Conference Chairs — https://www.vitra.com
- Hay About A Chair (AAC22) Product Architecture — https://hay.dk
- Extron Architectural Cable Cubby Enclosures — https://www.extron.com
