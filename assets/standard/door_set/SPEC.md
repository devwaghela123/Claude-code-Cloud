# door_set · v1 (12 Nov 2026)

Interior and exterior architectural doorset assemblies including frames, operating hardware, seals, and closers. Asset #30 in the AVITOR Standard Kit (Tier 3: Installation and Building Fabric).

Build: `cd /tmp && /Users/devwaghela/bpyenv/bin/python "/Users/devwaghela/JIVO DESK/Claude-code-Cloud/assets/standard/door_set/build.py"`

## Real Dimensions & Sources
| component | specification | dimensions (W x D x H) | source |
|---|---|---|---|
| interior flush wood door leaf | Solid core door with American walnut veneer & lipping | 900 x 44 x 2100 mm (5 mm floor clearance) | BS 4787 / IS 2202 Flush Wood Doorsets |
| hardwood rebate frame & casing | Solid hardwood rebate frame with 70 mm architrave | 1140 x 156 x 2220 mm (with 70x18 mm architrave) | Architectural Millwork Institute (AWI) Standards |
| lever handle & rose hardware | Brushed stainless lever handle on Ø52 mm round rose | Ø52 x 8 mm rose, Ø19 x 130 mm lever bar | BS EN 1906 Architectural Lever Handles & Knobs |
| magnetic floor door stop | Stainless floor stop with rubber buffer & magnetic catch | Ø30 x 45 mm post, Ø28 mm magnetic puck | Architectural Door Hardware Standards |
| frameless glass door leaf | 12 mm monolithic clear tempered safety glass | 1000 x 12 x 2400 mm with pencil polished edges | ASTM C1048 / EN 12150 Tempered Glass Doors |
| satin stainless patch fittings | Top and bottom pivot patch fittings with floor spring | 162 x 32 x 51 mm each (65 mm pivot offset) | Dorma Universal Patch Fittings Catalog |
| hydraulic floor spring closer | Flush stainless cover plate concealing concealed closer | 280 x 110 x 2 mm cover plate | Dorma BTS 80 / Geze TS 550 Floor Springs |
| vertical tubular pull handle | 600 mm back-to-back tubular stainless pull handle | Ø32 x 600 mm (400 mm post pitch, 45 mm offset) | ANSI / BHMA A156.6 Architectural Door Pulls |
| corner patch deadlock | Bottom corner patch lock with Euro cylinder keyway | 162 x 32 x 51 mm with floor dust-proof socket | Dorma Studio Classic Corner Locks |
| 2-hour fire-rated steel leaf | Insulated double-skin steel leaf with 100 kg/m³ rockwool | 1000 x 50 x 2100 mm (1.5 mm galvannealed skins) | BS 476 Part 22 / UL 10C / IS 3614 Fire Doors |
| pressed steel channel frame | 1.6 mm galvanized steel channel frame with 15 mm rebate | 1120 x 150 x 2160 mm wrap-around profile | HMMA 861 Hollow Metal Doors and Frames |
| intumescent perimeter seal | 15 x 4 mm intumescent graphite fire & smoke seal strip | Continuous along frame rebate head and jambs | BS EN 1634-1 Fire & Smoke Seals |
| commercial panic crash bar | ANSI Grade 1 full-width horizontal rim exit push-bar | 820 x 85 x 140 mm with safety red touch bar | ANSI / BHMA A156.3 Exit Devices, UL 305 |
| overhead hydraulic door closer | Rack-and-pinion surface door closer with scissor arm | 240 x 55 x 55 mm body with adjustable valves | EN 1154 / ANSI A156.4 Overhead Door Closers |
| ceramic fire vision panel | 200 x 600 mm multi-laminate ceramic fire glass | 200 x 25 x 600 mm with screw-on steel cassette | BS 476-22 Fire-Resisting Glazed Cassettes |

## Bounds & Stats
- `STD_door_set__flush_wood_veneer`: 1140.0 x 400.5 x 2220.0 mm, **6,688 tris**
- `STD_door_set__frameless_glass`: 1025.0 x 136.0 x 2417.5 mm, **5,568 tris**
- `STD_door_set__fire_rated_steel`: 1120.0 x 184.5 x 2160.0 mm, **6,368 tris**
- Total combined triangles across all 3 variants: **18,624 tris** (Well within secondary asset budget ≤ 80,000 tris).
- Cycles 720p frame render time (Apple M-series CPU, 48 samples): **~26.2 s / frame** (Total 3-view contact sheet 81.38 s).

## Variants
1. `flush_wood_veneer`:
   - Luxury interior architectural flush doorset (900 x 2100 mm leaf).
   - Solid particleboard / timber stave core finished in rich natural American walnut veneer (`wood_walnut_veneer`) with 6 mm hardwood lipping on all four edges.
   - Solid hardwood rebate frame (`wood_hardwood_frame`) with 70 x 18 mm architrave casing on both room faces and perimeter acoustic buffer seal.
   - Architectural brushed stainless steel lever handle on Ø52 mm round rose with matching Euro-profile key escutcheons and stainless mortise strike plate.
   - 3 stainless steel ball-bearing butt hinges (102 x 76 mm) mortised into frame and leaf.
   - Matching cylindrical magnetic floor door stop with rubber bumper and magnetic receiver puck.
2. `frameless_glass`:
   - Modern commercial frameless storefront entrance door (1000 x 2400 mm).
   - 12 mm monolithic clear tempered safety glass (`glass_tempered_clear`) with polished pencil edges and corner radius cuts.
   - Satin finish stainless steel bottom and top patch fittings with pivot bushings.
   - Concealed hydraulic floor spring door closer (Dorma BTS80 style) with flush stainless steel floor cover plate (280 x 110 x 2 mm).
   - 600 mm vertical tubular stainless steel pull handle (Ø32 mm) mounted back-to-back with protective silicone glass gaskets.
   - Low-profile bottom corner patch deadlock with brass Euro-profile keyway and floor dust-proof strike socket.
3. `fire_rated_steel`:
   - 2-hour certified insulated double-skin steel fire doorset (1000 x 2100 mm leaf).
   - 1.5 mm galvannealed steel face sheets with 100 kg/m³ high-density mineral wool core (`mineral_wool_core`) and internal interlocking vertical stiffeners.
   - Heavy 1.6 mm pressed galvanized steel wrap-around channel frame (1120 x 2160 x 150 mm) in slate grey epoxy powder-coat (`steel_fire_grey`).
   - Continuous 15 x 4 mm intumescent graphite fire & smoke seal strip embedded into frame rebate.
   - Full-width commercial ANSI Grade 1 panic exit crash push-bar with high-visibility safety red touch bar (`panic_red`) and stainless rim latch bolt.
   - Overhead cast aluminium automatic hydraulic door closer (`steel_closer_silver`) with articulated scissor arm and valve adjustment screws.
   - 200 x 600 mm ceramic fire-rated safety vision panel with screw-on two-piece steel glazing cassette frame.
   - 3 heavy-duty stainless steel template fire hinges (102 x 102 x 3 mm).

## Origin & Orientation
- **Origin:** (0, 0, 0) at finished floor level centre. Front faces `-Y` (pull side faces `-Y`, push side faces `+Y`).

## Materials
- Woods & Veneers: `wood_walnut_veneer` (#3C261A, rough 0.38, subtle grain), `wood_hardwood_frame` (#321E14, rough 0.42)
- Glazing: `glass_tempered_clear` (rough 0.010, trans 1.0, ior 1.52), `glass_fire_ceramic` (trans 0.92, ior 1.54)
- Steels & Metals: `steel_fire_grey` (#52565A, rough 0.48), `steel_closer_silver` (#A8ADB2, metal 0.8, rough 0.30), `stainless`, `brass`
- Safety & Insulation: `panic_bar_red` (#BA1B1B, rough 0.35), `mineral_wool_core` (#A89E78, rough 0.92), `intumescent_seal_graphite` (#1F2022, rough 0.85), `rubber_bumper_black` (#141517, rough 0.75)

## Sources
- BS 476 Part 22 & BS EN 1634-1 (Methods for determination of the fire resistance of non-loadbearing elements of construction - Door assemblies)
- ANSI / BHMA A156.1 (Butt Hinges), A156.3 (Exit Devices), A156.4 (Door Controls - Closers), A156.6 (Door Hardware)
- IS 2202 Part 1 (Specification for Wooden Flush Door Shutters - Solid Core Type)
- IS 3614 (Fire Check Doors - Specification)
- ASTM C1048 Standard Specification for Heat-Strengthened and Fully Tempered Flat Glass
- HMMA 861 (Hollow Metal Manufacturers Association: Guide Specifications for Commercial Hollow Metal Doors and Frames)
- Dorma BTS 80 Floor Spring & Universal Patch Fittings Technical Manual
