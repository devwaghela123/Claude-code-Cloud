# cable_tray · v1 (12 Nov 2026)

Electrical containment systems: perforated sheet steel cable tray, heavy industrial cable ladder, and wire mesh basket tray. Asset #24 in the AVITOR Standard Kit (Tier 3: Installation & Building Fabric).

Build: `cd /tmp && /Users/devwaghela/bpyenv/bin/python "/Users/devwaghela/JIVO DESK/Claude-code-Cloud/assets/standard/cable_tray/build.py"`

## Real Dimensions & Sources
| component | specification | dimensions (W x D x H) | source |
|---|---|---|---|
| perforated tray | Perforated sheet steel cable tray | 300 x 1600 x 50 mm (flange 50 mm, gauge 1.5 mm) | Legrand P31 / OBO Bettermann RKS-Magic 50x300 |
| cable ladder | Heavy industrial C-channel cable ladder | 450 x 1600 x 100 mm (side rail 100x25 mm) | Cooper B-Line Series 24A / Oglaend LOE-100 |
| wire mesh basket | Stainless steel wire mesh basket tray | 200 x 1606 x 55 mm (wire Ø4.5 mm, 50x100 mm grid) | Legrand Cablofil CF54/200 / OBO Bettermann GR-Magic |
| trapeze strut channel | Unistrut P1000 slotted cold-formed channel | 41.3 x 41.3 x 420-600 mm (2.5 mm steel gauge) | Unistrut General Engineering Catalog No. 18 |
| drop rods & hardware | Continuous all-thread suspension rods | M10 / M12 threaded rods with dual hex locknuts | ISO 965 / DIN 975 metric threaded rods |
| fishplate couplers | External bolted sheet splice plates | 180 x 2 x 40 mm with 4x M6 coach bolts | Legrand P31 Coupler Plates Catalog |
| ladder splice plates | Heavy 8-hole splice connector plates | 200 x 3.5 x 75 mm with 8x M10 coach bolts | Cooper B-Line 9A-1008 Splice Connectors |
| wire basket clips | Quick-snap toolless splice clips | 40 x 8 x 30 mm stamped stainless couplers | Legrand Cablofil Faslock / EDRN Fast Couplers |
| trefoil cable cleats | Cast aluminum trefoil restraint cleats | 110 x 35 x 70 mm with M10 clamp studs | Ellis Patents Emperor / CMP Products Trefoil Cleats |

## Bounds & Stats
- `STD_cable_tray__perforated_tray`: 420.0 x 1600.0 x 524.0 mm, **28,248 tris**
- `STD_cable_tray__cable_ladder`: 600.0 x 1600.0 x 522.0 mm, **24,816 tris**
- `STD_cable_tray__wire_basket`: 230.0 x 1606.3 x 484.0 mm, **19,600 tris**
- Total combined triangles across all 3 variants: **72,664 tris** (Well within secondary asset budget ≤ 80,000 tris).
- Cycles 720p frame render time (Apple CPU, 48 samples): **~39.5 s / frame** (Total 3-view contact sheet 133.16 s).

## Variants
1. `perforated_tray`:
   - 300 mm width x 50 mm height x 1.600 m length run in pre-galvanized sheet steel (`std.M("galvanized")`, gauge 1.5 mm).
   - Rolled safety top return flanges on side walls to protect cable sheathing during pull-through.
   - Stamped ventilation slot perforations arranged in staggered 2-slot / 3-slot alternating arrays along the floor plate.
   - Mid-span joint at Y = 0.0 m connected by two external side fishplate couplers (180 x 40 x 2 mm) fastened with 8x M6 carriage coach bolts and hex flanged nuts, plus bottom joint tie plate.
   - Dual Unistrut P1000 trapeze hangers at Y = -0.400 m and +0.400 m with M10 threaded drop rods extending to Z = +0.450 m, complete with P1068 square channel washers, dual locknuts, tray Z-clamps, and ceiling anchor brackets.
   - Low-voltage cabling: 4-core 35 mm² XLPE low-voltage power feeder cable (Ø26 mm), 4-core 16 mm² sub-cable (Ø18 mm), and two instrumentation/control cables (Ø12 mm) bound with black nylon cable ties with moulded ratchet buckles every 300 mm.
2. `cable_ladder`:
   - Heavy industrial cable ladder with 450 mm cable laying width and 100 mm side rail depth in hot-dip galvanized steel.
   - C-channel side rails (100 mm web x 25 mm flange with inward stiffening lip) with tubular rungs (30 x 20 mm) welded at 250 mm centers, featuring slotted cable-tie perforations.
   - External 8-hole heavy splice connector plates (200 x 75 x 3.5 mm) at Y = 0.0 m secured with 16x M10 cup-head square-neck coach bolts.
   - Heavy Unistrut P1000 trapeze supports at Y = -0.400 m and +0.400 m on M12 threaded drop rods with cast hold-down clamp brackets securing ladder bottom flanges.
   - Heavy industrial power bundle: 3x single-core 300 mm² copper armored cables (Ø38 mm) in trefoil formation, clamped with cast aluminum trefoil cleats (Ellis Patents class) at Y = -0.500, 0.0, and +0.500 m.
   - Protective 70 mm² earth ground conductor (Ø15 mm green/yellow insulation) clamped alongside the right side rail.
3. `wire_basket`:
   - Welded wire mesh basket tray (200 mm width x 55 mm depth x 1.606 m length) constructed from Ø4.5 mm AISI 304 stainless steel wire (`std.M("stainless")`) in a 50 x 100 mm rectangular grid.
   - Smooth T-weld top rim edge along both sides to eliminate sharp wire ends and prevent cable snagging.
   - Quick-snap toolless splice joiners (Cablofil Faslock / EDRN style) at Y = 0.0 m with interlocking bent tabs gripping longitudinal and bottom wires.
   - Central suspension hanger system: stainless steel cross-hanger brackets underneath at Y = -0.400 m and +0.400 m with single central M10 threaded drop rods extending to ceiling anchor plates at Z = +0.450 m.
   - Structured data cabling: dual 12-cable Cat6A UTP bundles (Ø28 mm looms in vibrant blue and purple) secured with 20 mm wide black Velcro hook-and-loop wrap straps every 250 mm.

## Origin & Orientation
- **Origin:** (0, 0, 0) at floor/base centre under the tray run. The tray run extends along `Y` from `-0.800 m` to `+0.800 m`.
- **Front:** Faces `-Y`, showcasing the open tray cross-section, internal cabling profile, side rails, and suspension drop rods.
- **Top:** Drops rods rise along `+Z` to ceiling slab interface at `Z = +0.450 m`.

## Materials
- Metals & Finishes: `std_galvanized` (#A9ADB0, rough 0.38, metal 1.0, bump 0.05), `std_steel_brushed` (#B8BBBE, rough 0.30, metal 1.0), `std_stainless` (#C9CCCF, rough 0.22, metal 1.0), `tray_cleat_alu` (#9CA3AF, rough 0.38, metal 0.75)
- Cable Sheathing: `tray_cable_xlpe` (#1A1B1D, rough 0.45), `tray_cat6_blue` (#1D4ED8, rough 0.35), `tray_cat6_purple` (#6D28D9, rough 0.35), `tray_earth_yellow` (#D97706, rough 0.40)
- Hardware & Straps: `std_black_plastic` (#151617, rough 0.45), `tray_velcro_strap` (#27272A, rough 0.85, bump 0.15)

## Sources
- Legrand Cable Management Systems (P31 Perforated Tray & Cablofil Wire Mesh) — https://www.legrand.com
- OBO Bettermann Cable Tray & Mesh Systems (RKS-Magic / GR-Magic) — https://www.obo-bettermann.com
- Cooper B-Line Industrial Cable Ladder Systems Catalog — https://www.eaton.com
- Oglaend System Heavy Duty Cable Ladders (LOE Series) — https://www.oglaend-system.com
- Unistrut Metal Framing General Engineering Catalog No. 18 — https://www.unistrut.com
- Ellis Patents Trefoil Cable Cleats Specifications (Emperor / Vulcan) — https://www.ellispatents.com
