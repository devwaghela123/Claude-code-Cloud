# ladder_railing · v1 (12 Nov 2026)

Rooftop and plantroom access cat ladder and perimeter safety guard railing. Asset #28 in the AVITOR Standard Kit (Tier 3: Installation and Building Fabric).

Build: `cd /tmp && /Users/devwaghela/bpyenv/bin/python "/Users/devwaghela/JIVO DESK/Claude-code-Cloud/assets/standard/ladder_railing/build.py"`

## Real Dimensions & Sources
| component | specification | dimensions (W x D x H) | source |
|---|---|---|---|
| caged cat ladder | 450 mm inside clear width, 300 mm rung spacing, 200 mm wall standoff | 758 x 624 x 4100 mm (landing at 3.0 m, top at 4.1 m) | OSHA 1910.28, BS 4211:2005 + A1:2008 Cat Ladders |
| safety cage hoops | Semi-circular hoops (Ø650 mm inside, 50x6 mm flat bar) starting at 2.2 m | Ø650 mm clear radius, 5 hoops @ 450-900 mm pitch | OSHA 1910.28(b)(9), BS 4211 Sec 5.4 Cage Standards |
| flared walk-through stanchions | Stringers flare to 600 mm width, extending 1.1 m above roof landing | 600 x 300 x 1100 mm egress frame | BS 4211 Section 5.6 Walk-Through & Handrail Extensions |
| self-closing safety gate | Spring-hinged safety gate across 600 mm walkthrough | 540 x 50 x 400 mm tubular gate | OSHA 1910.28(b)(9)(iv), ANSI/ASSE A1264.1 Safety Gates |
| perimeter guard railing | Modular 2-rail galvanized railing (1.1 m high, 2.4 m modular bay) | 2700 x 500 x 1226 mm (with concrete curb strip) | OSHA 1910.29(b) Guardrail Systems, NBC 2016 Part 4 |
| railing posts & handrails | Ø48.3 mm (1.5" NB) top rail & posts, Ø33.7 mm (1" NB) mid-rail | Ø48.3 mm @ 1100 mm, Ø33.7 mm @ 550 mm | Kee Klamp / BS EN ISO 14122-3 Guardrails |
| toe-board / kickplate | 150 mm high x 3 mm thick continuous galvanized sheet | 2400 x 4 x 150 mm (10 mm gap above floor) | OSHA 1910.29(k) Toeboards (min 3.5 inches / 90 mm; 150 mm used) |
| base fixing flanges | 150 x 150 x 10 mm plates with gussets & 4x M12 stainless anchors | 150 x 150 x 10 mm plate, M12 studs | Structural steel baseplate connection standards |
| equipment plant deck | 1200 x 1200 mm elevated service platform at 900 mm elevation | 1280 x 1335 x 2022 mm (total height with 1.1 m railing) | BS EN ISO 14122-2 Working Platforms & Walkways |
| deck safety grating | Heavy-duty serrated Grip-Strut open mesh galvanized tread | 1160 x 1160 x 30 mm | McNICHOLS Grip Strut Safety Grating Catalog |
| structural platform frame | PFC 100x50 mm channel perimeter + 4x SHS 60x60x4 mm columns | 1200 x 1200 x 900 mm support frame | AISC / IS 808 Steel Channel & Hollow Section Tables |
| short access ladder | 4-rung cat ladder (450 mm width, 225 mm rise) with handrail grab | 450 x 80 x 1900 mm (1.0 m extension above deck) | BS EN ISO 14122-4 Fixed Ladders |

## Bounds & Stats
- `STD_ladder_railing__caged_ladder`: 757.9 x 624.0 x 4100.0 mm, **19,752 tris**
- `STD_ladder_railing__perimeter_railing`: 2700.0 x 500.0 x 1226.0 mm, **9,192 tris**
- `STD_ladder_railing__plant_deck_combo`: 1280.0 x 1335.0 x 2022.0 mm, **8,604 tris**
- Total combined triangles across all 3 variants: **37,548 tris** (Well within secondary asset budget ≤ 80,000 tris).
- Cycles 720p frame render time (Apple M-series CPU, 48 samples): **~40.6 s / frame** (Total 3-view contact sheet 121.85 s).

## Variants
1. `caged_ladder`:
   - Heavy-duty vertical galvanized steel cat ladder complying with OSHA 1910.28 and BS 4211.
   - Stringers formed from 65 x 10 mm flat bar, providing 450 mm inside ladder width.
   - 10 solid serrated round rungs (Ø25 mm) welded at uniform 300 mm pitch between Z = 0.300 m and 3.000 m.
   - 4 pairs of wall standoff brackets maintaining 200 mm clearance from building wall, anchored by M12 stainless chemical anchor studs.
   - Safety cage starting at Z = 2.200 m above floor (exceeding OSHA 2.1 m requirement), featuring a bottom bell-mouth flared entry hoop (Ø750 mm) and 4 intermediate circular hoops (Ø650 mm inside) formed from 50x6 mm flat bar.
   - 5 continuous vertical flat-bar straps (30 x 5 mm) connecting all hoops from Z = 2.2 m to 4.0 m.
   - Top walk-through stanchions flaring outward from 450 mm to 600 mm clear egress width, extending 1.1 m above the roof landing with radiused return handrails.
   - Self-closing spring-loaded safety gate in high-visibility safety yellow (`safety_yellow`) spanning the walk-through opening with heavy torsion spring barrel and rubber stop bumper.
2. `perimeter_railing`:
   - Modular industrial two-rail galvanized guard railing system (1.1 m high, 2.4 m modular run).
   - Upright posts formed from Ø48.3 mm (1.5" NB schedule 40) pipe spaced at 1.2 m centers, welded to 150x150x10 mm base flange plates with triangular stiffening gussets and 4x M12 stainless anchor studs.
   - Top continuous handrail (Ø48.3 mm) at 1.100 m elevation and mid-rail (Ø33.7 mm) at 0.550 m elevation.
   - Kee Klamp style modular slip-on Tee fittings and elbow caps connecting rails to uprights.
   - Continuous 150 mm high x 3 mm thick galvanized steel toe-board / kickplate along base (preventing falling tools and debris per OSHA 1910.29(k)).
3. `plant_deck_combo`:
   - Integrated rooftop equipment maintenance platform (1200 x 1200 mm deck at 900 mm elevation) designed for servicing elevated chillers, condensers, and air handlers.
   - 4 heavy square columns (SHS 60x60x4 mm) with baseplates and 100x50 mm steel channel perimeter frame.
   - Non-slip serrated open-mesh Grip-Strut safety grating deck (30 mm thick) supported on 5 internal cross ribs.
   - Wrap-around 1.1 m high two-rail safety railing on left, back, and right sides with continuous 150 mm kickplates.
   - Short 4-rung access ladder on front face (450 mm width, 225 mm rise) with extended vertical grab stanchions rising 1.0 m above platform deck for safe step-off.

## Origin & Orientation
- **Origin:** (0, 0, 0) at finished floor / deck level. Front faces `-Y` (viewer looks towards ladder climbing face / railing face).

## Materials
- Structural Metals: `galvanized` (heavy hot-dip zinc coating, rough 0.38, metal 1.0), `steel_structural_dark` (#424548, rough 0.45, metal 0.9), `stainless` (M12 anchors, fasteners, rungs)
- Safety & Finishes: `safety_gate_yellow` (#F2B800, rough 0.35), `rubber_bumper_black` (#141517, rough 0.75), `grip_strut_galv` (#9FA3A6, rough 0.38, metal 0.95), `deck_slab_concrete` (#8A8C89, rough 0.82)

## Sources
- OSHA Standard 29 CFR 1910.28 (Duty to have fall protection and falling object protection - Fixed Ladders & Cages)
- OSHA Standard 29 CFR 1910.29 (Fall protection systems and falling object protection - Criteria and practices)
- BS 4211:2005 + A1:2008 (Specification for permanently fixed ladders - Safety cages, walk-through and gates)
- BS EN ISO 14122-3 & 14122-4 (Safety of machinery - Permanent means of access to machinery - Stairs, stepladders, guard-rails, and fixed ladders)
- National Building Code of India (NBC 2016) Part 4: Fire & Life Safety - Rooftop Access & Parapet Guardrails
- McNICHOLS Grip Strut Safety Grating Technical Specifications & Load Tables
