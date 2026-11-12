# roof_parapet · v1 (12 Nov 2026)

Building envelope rooftop parapet, coping, and terrace waterproofing edge. Asset #26 in the AVITOR Standard Kit (Tier 3: Installation and Building Fabric).

Build: `cd /tmp && /Users/devwaghela/bpyenv/bin/python "/Users/devwaghela/JIVO DESK/Claude-code-Cloud/assets/standard/roof_parapet/build.py"`

## Real Dimensions & Sources
| component | specification | dimensions (W x D x H) | source |
|---|---|---|---|
| Indian brick parapet wall | 230 mm brickwork + 15 mm cement plaster on both faces | 2000 x 260 x 1100 mm | CPWD Specifications (Vol 1 & 2 - Brickwork & Plastering), IS 2212 |
| precast concrete coping stone | Precast stone with 20 mm weather overhang & drip throating | 2000 x 300 x 75 mm | IS 1200 Part 6 (Coping stones), CPWD Section 12 |
| white china mosaic terrace | Broken glazed ceramic tiles bedded in cement mortar | 2000 x 800 x 25 mm | IS 2645, IS 1346, CPWD Specification for Terrace China Mosaic |
| 45° waterproofing fillet / cove | Watertight mortar chamfer at wall-slab junction | 2000 x 75 x 75 mm | IS 3067 (Code of Practice for General Design & Waterproofing) |
| raglet chase & flashing | 20x20 mm chase cut with bitumen flashing & PU sealant | 2000 x 20 x 120 mm | ASTM D4586, NRCA Roofing & Waterproofing Manual |
| cast iron scupper hopper | Through-wall chute (160x110 mm) with collector hopper box | 240 x 160 x 260 mm hopper, Ø110 mm spigot | BS 460 / IS 1230 Cast Iron Rainwater Pipes & Fittings |
| cast RCC parapet upstand | 150 mm thick cast reinforced concrete parapet wall | 2000 x 150 x 1100 mm | IS 456 (Plain & Reinforced Concrete Code of Practice) |
| liquid PU waterproof coating | Liquid-applied elastomeric polyurethane membrane | 2000 x 800 x 4 mm | ASTM D6083 / DIN 18195 Liquid Applied Roofing Systems |
| aluminium counter-flashing | Extruded termination bar with hex anchors @ 200 mm c/c | 2000 x 6 x 35 mm | NRCA Roof Flashing Details, SMACNA Architectural Sheet Metal |
| overflow weep spouts | Twin Ø75 mm PVC / stainless spouts with 45° drip-edge | Ø75 x 310 mm (projects 120 mm past face) | International Plumbing Code (IPC) Sec 1106 Parapet Overflows |
| concrete curb upstand | 200 mm thick reinforced concrete curb upstand | 2000 x 200 x 500 mm | NBC 2016 Part 4 / OSHA 1910.29 Parapet Heights |
| two-rail parapet guardrail | Ø48.3 mm top rail, Ø33.7 mm mid-rail on curb | 2008 x 200 x 600 mm (1100 mm total barrier) | OSHA 1910.29(b) Guardrail Systems, NBC India 2016 |
| torch-on APP bitumen membrane | Mineral slate granule surfaced APP modified bitumen sheet | 2000 x 800 x 5 mm (with 50x50 mm cant strip) | ASTM D6222 / IS 7193 Grade APP Modified Bitumen |
| horizontal box spout | Galvanized rectangular drainage chute through curb | 160 x 380 x 90 mm (projects 150 mm) | SMACNA Architectural Sheet Metal Manual (Scuppers) |

## Bounds & Stats
- `STD_roof_parapet__brick_coping_mosaic`: 2000.0 x 1230.0 x 1342.0 mm, **4,260 tris**
- `STD_roof_parapet__concrete_membrane`: 2000.0 x 1100.0 x 1250.0 mm, **7,588 tris**
- `STD_roof_parapet__commercial_railed`: 2008.0 x 1170.0 x 1276.0 mm, **6,584 tris**
- Total combined triangles across all 3 variants: **18,432 tris** (Well within secondary asset budget ≤ 80,000 tris).
- Cycles 720p frame render time (Apple M-series CPU, 48 samples): **~24.5 s / frame** (Total 3-view contact sheet 77.61 s).

## Variants
1. `brick_coping_mosaic`:
   - Traditional Indian residential/commercial terrace roof edge.
   - 230 mm thick Indian brick masonry core with 15 mm cement plaster on inner and outer vertical faces (total thickness 260 mm, height 1.1 m).
   - Precast concrete coping stone (300 mm wide, 75 mm thick, 20 mm overhang on both faces) with dual 10x10 mm underside drip throating grooves and weather joints at 1.0 m intervals.
   - Finished white china mosaic terrace floor (broken glazed white porcelain chips bedded in waterproof cement mortar) reflecting solar heat.
   - 45° triangular waterproofing cove / mortar fillet (75 x 75 mm) eliminating the sharp corner at the wall-to-terrace junction.
   - Bituminous flashing membrane tucked 20 mm into a horizontal raglet chase at Z = +0.220 m and sealed with continuous polyurethane sealant.
   - Cast-iron through-wall scupper mouth with slotted strainer grate on terrace side and decorative cast-iron hopper box (240 x 160 x 260 mm) with Ø110 mm rainwater downpipe socket on exterior face.
2. `concrete_membrane`:
   - Modern high-rise monolithic reinforced concrete (RCC) parapet upstand (150 mm thick, 1.1 m high).
   - Seamless liquid-applied elastomeric polyurethane (PU) waterproof membrane (`pu_membrane_grey`) coating terrace deck and turning up the wall to 300 mm height.
   - Extruded aluminium counter-flashing termination bar (35 x 4 mm) secured with stainless steel hex anchor screws and neoprene washers at 200 mm centers, topped with a continuous PU sealant bead.
   - Needle-punched geotextile fleece protection layer beneath deck finishes.
   - Twin Ø75 mm stainless / PVC overflow weep spouts at Z = +0.080 m with outer drip rings discharging 120 mm past building facade.
3. `commercial_railed`:
   - Low commercial concrete parapet curb (500 mm high, 200 mm thick) topped with a 600 mm two-rail galvanized steel guard railing, providing a full 1.1 m safety barrier.
   - Torch-on APP (Atactic Polypropylene) modified bitumen membrane with slate mineral granule surface dressed up the curb over a 50x50 mm 45° cant strip and clamped beneath an aluminium termination bar.
   - Railing features 3 upright posts (Ø48.3 mm schedule 40 pipe) welded to 140x140x10 mm base plates anchored with 4x M12 stainless chemical studs into the curb top.
   - Continuous Ø48.3 mm top handrail at 1.100 m elevation and continuous Ø33.7 mm mid-rail at 0.800 m elevation.
   - Galvanized rectangular box scupper chute (160 x 90 mm) passing through the curb and projecting 150 mm outward with an intake collar.

## Origin & Orientation
- **Origin:** (0, 0, 0) at the finished terrace deck surface. Front faces `-Y` (viewer stands on the terrace looking towards the parapet wall at `-Y`, while exterior facade extends towards `+Y`).

## Materials
- Masonry & Concrete: `cement_plaster_warm` (#A69F95, rough 0.88), `brick_terracotta` (#984E34, rough 0.92), `precast_coping_stone` (#9C9993, rough 0.82), `concrete_rcc_grey` (#888986, rough 0.82), `curb_concrete` (#828481, rough 0.80)
- Waterproofing & Membranes: `china_mosaic_white` (#F2F2EE, rough 0.18, coat 0.5), `bitumen_flashing` (#1E1E20, rough 0.72), `pu_membrane_grey` (#6E7378, rough 0.45, coat 0.25), `app_bitumen_slate` (#2B2D2F, rough 0.82), `geotextile_drainage` (#4E5154, rough 0.95), `pu_sealant_black` (#151617, rough 0.60)
- Metals: `cast_iron_hopper` (#28292B, metal 0.85, rough 0.52), `galvanized`, `stainless`, `alum_flashing_strip` (#B5B9BC, metal 0.9, rough 0.28)
- Plastics: `pvc_weep_pipe` (#7D8286, rough 0.38)

## Sources
- Central Public Works Department (CPWD) Specifications 2019 (Vol 1 & 2 - Brickwork, Plastering, Waterproofing with China Mosaic)
- IS 1200 Part 6 (Indian Standard: Method of Measurement of Building and Civil Engineering Works - Brickwork and Copings)
- IS 2645 & IS 1346 (Code of Practice for Waterproofing of Roofs with Bitumen Felts & Integral Waterproofing Compounds)
- National Building Code of India (NBC 2016) Part 4: Fire & Life Safety - Parapets & Guardrails
- OSHA 1910.29 Guardrail Systems & Falling Object Protection Criteria (1.1 m / 42-inch guardrail standards)
- ASTM D6083 Standard Specification for Liquid Applied Acrylic & Polyurethane Coating in Roofing
- SMACNA Architectural Sheet Metal Manual (7th Edition: Scuppers, Flashing & Gutters)
