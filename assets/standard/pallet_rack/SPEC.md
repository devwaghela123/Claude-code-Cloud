# pallet_rack · v1 (12 Nov 2026)

Heavy-duty industrial warehouse pallet racking systems, selective bays, drive-in racking, and cantilever storage. Asset #59 in the AVITOR Standard Kit (Film 04: Factory Pack).

Build: `cd /tmp && /Users/devwaghela/bpyenv/bin/python "/Users/devwaghela/JIVO DESK/Claude-code-Cloud/assets/standard/pallet_rack/build.py"`

## Real Dimensions & Sources
| component | specification | dimensions (W x D x H) | source |
|---|---|---|---|
| standard selective bay | 2700 mm beam bay with 3 load levels | 2762.0 x 1184.0 x 4800.0 mm | Dexion / Interlake Mecalux / Ridg-U-Rak |
| drive-in racking | High-density forklift tunnel bay | 2680.0 x 1220.0 x 4810.0 mm | SSI Schaefer / Stow Drive-In Systems |
| cantilever rack | Structural wide-flange I-beam column rack | 2400.0 x 1280.0 x 4800.0 mm | Cogan / Heartland Industrial Racking |
| standard pallet beam | Roll-formed box step beam (120 x 50 mm) | 2500–2700 mm clear length | RMI MH16.1 Specification for Industrial Steel Racks |
| wooden pallet & cargo | Standard EUR / GMA pallet + shrinkwrapped cargo | 1200 x 800 x 950 mm | ISO 6780 / EPAL European Pallet Association |

## Bounds & Stats
- `STD_pallet_rack__standard_heavy_duty`: 2762.0 x 1184.0 x 4800.0 mm, **35,992 tris**
- `STD_pallet_rack__drive_in_rack`: 2680.0 x 1220.0 x 4810.0 mm, **19,776 tris**
- `STD_pallet_rack__cantilever_rack`: 2400.0 x 1280.0 x 4800.0 mm, **11,572 tris**
- Total combined triangles across all 3 variants: **67,340 tris** (Well within secondary asset budget ≤ 80,000 tris).
- Cycles 720p frame render time (Apple M-series CPU, 48 samples): **~36.7 s / frame** (Total 3-view contact sheet 110.25 s).

## Variants
1. `standard_heavy_duty`:
   - 2700 mm wide x 1100 mm deep x 4800 mm tall selective warehouse pallet rack bay.
   - 2 roll-formed steel upright truss frames in safety blue (`steel_safety_blue`) with heavy floor baseplates, anchor bolts, and galvanized diagonal/horizontal lacing bars.
   - 3 beam levels (Z = 0.500, 1.900, 3.300 m) with roll-formed box step beams in safety orange (`steel_safety_orange`) and yellow locking safety pins.
   - Galvanized wire mesh waterfall decking panels with flared support hat channels.
   - Loaded wooden pallets (`wood_pallet_pine`) with shrink-wrapped cardboard cargo cartons on each level.
   - High-visibility safety yellow floor column impact protectors (`steel_safety_yellow`) with hazard stripes.
2. `drive_in_rack`:
   - 2700 x 1200 x 4800 mm high-density drive-in / drive-through racking bay for forklift access.
   - Heavy structural steel channel uprights with side tie struts.
   - Continuous galvanized pallet support guide rails at 3 elevations (Z = 1.200, 2.400, 3.600 m).
   - Top overhead tie beams and rear X-bracing tension rods leaving an open 2300 mm clear drive-in tunnel.
   - Floor-mounted heavy yellow steel wheel guide tracks with flared entry shoes to protect columns from forklift wheels.
3. `cantilever_rack`:
   - 2400 x 1280 x 4800 mm heavy-duty industrial cantilever rack system for long materials.
   - 2 structural wide-flange I-beam columns (W10 profile) on heavy base channel beams anchored to the floor.
   - 4 levels of heavy tapered cantilever arms in safety orange with vertical end stop pins.
   - Rear horizontal tie beams and diagonal steel tension cross-bracing with turnbuckles.
   - Stored cargo bundles of structural steel pipes and dimensional timber lumber across the arms.

## Origin & Orientation
- **Origin:** (0, 0, 0) at floor level. Front faces `-Y` (forklift approach direction).

## Materials
- Safety Metals: `steel_safety_blue` (#184E88, rough 0.35), `steel_safety_orange` (#E85A04, rough 0.35), `steel_safety_yellow` (#F2B200, rough 0.35), `steel_galvanized` (#B0B6BC, metal 0.9), `steel_structural_dark` (#42464C)
- Goods & Stored Cargo: `wood_pallet_pine` (#C8AB82, rough 0.60), `cardboard_kraft_box` (#A88358, rough 0.65), `plastic_shrinkwrap` (trans 0.72, coat 0.8), `steel_pipes_bundle` (#4E5256, metal 1.0)
- Fasteners: `steel_hardware_bolt` (#909498, metal 1.0)

## Sources
- RMI (Rack Manufacturers Institute) MH16.1: Specification for the Design, Testing and Utilization of Industrial Steel Storage Racks
- FEM 10.2.02: The Design of Static Steel Pallet Racking
- Dexion Industrial Pallet Racking Manuals — https://www.dexion.com
- Interlake Mecalux Selective Pallet Racking Guide — https://www.interlakemecalux.com
- OSHA 1910.176: Materials Handling and Storage Standards
