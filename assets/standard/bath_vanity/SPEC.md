# bath_vanity · v1 (12 Nov 2026)

Architectural residential bathroom vanities, double washstands, and powder room basins. Asset #73 in the AVITOR Standard Kit (Film 01 Residential Support pack).

Build: `cd /tmp && /Users/devwaghela/bpyenv/bin/python "/Users/devwaghela/JIVO DESK/Claude-code-Cloud/assets/standard/bath_vanity/build.py"`

## Real Dimensions & Sources
| component | specification | dimensions (W x D x H) | source |
|---|---|---|---|
| floating double basin | 1800 x 520 mm floating smoked eucalyptus vanity with Corian basins + arched mirror | 1800 x 520 x 1600 mm (countertop H: 880 mm, mirror top: 2000 mm) | Antonio Lupi / Salvatori Floating Vanity Systems |
| monolithic terrazzo single | 1000 x 500 mm floor-standing terrazzo block with ramp basin & circular mirror | 1000 x 500 x 1890 mm (countertop H: 850 mm, mirror top: 1890 mm) | Agape / Kast Concrete Architectural Basins |
| powder room compact | 700 x 420 mm micro-cement floating vanity with fluted vessel & pill mirror | 700 x 420 x 1560 mm (countertop H: 780 mm, rim H: 920 mm) | Cielo / Noken Porcelanosa Compact Powder Room Systems |
| vanity ergonomics & clearances | Standard residential washbasin heights, knee clearance, and spout clearance | Countertop H: 850–900 mm, spout H above basin: 160–220 mm | ASME A112.19.2 / ADA & Residential Bath Standards |

## Bounds & Stats
- `STD_bath_vanity__floating_double_basin`: 1800.0 x 520.0 x 1600.0 mm, **5,180 tris**
- `STD_bath_vanity__monolithic_terrazzo_single`: 1000.0 x 500.0 x 1890.0 mm, **5,536 tris**
- `STD_bath_vanity__powder_room_compact`: 700.0 x 420.0 x 1560.0 mm, **6,136 tris**
- Total combined triangles across all 3 variants: **16,852 tris** (Well within standard asset budget ≤ 80,000 tris).
- Cycles 720p 3-view contact sheet render time (Apple Silicon CPU, 48 samples): **58.83 s**.

## Variants
1. `floating_double_basin`:
   - 1800 x 520 x 480 mm wall-hung floating vanity in rich dark smoked eucalyptus wood (`wood_smoked_eucalyptus`).
   - Four handleless soft-close drawer fronts with 45° mitred finger pull edges and dark shadow reveals.
   - 20 mm seamless matte white Corian top (`solid_surface_corian_white`) with dual integrated molded basins (520 x 360 x 130 mm deep) and flush linear slotted Corian waste covers.
   - Dual wall-mounted matte black spout assemblies (`faucet_matte_black`) with knurled cross mixer handles and circular escutcheon plates.
   - Full-width arched bathroom mirror with perimeter matte black aluminum slimline frame and warm 2700K indirect LED halo illumination (`led_mirror_halo_warm`).
2. `monolithic_terrazzo_single`:
   - 1000 x 500 x 850 mm floor-standing architectural vanity block in warm aggregate terrazzo (`terrazzo_aggregate_warm`).
   - Seamless sloping ramp basin geometry (14° slope) terminating in a concealed linear slot drain.
   - Open lower solid European oak slatted shelf (`wood_oak_natural`) with 7 slats, holding a neatly folded stack of luxury white spa bath towels (`fabric_towel_white`).
   - Wall-mounted brushed brass spout and single-lever joystick mixer (`brass_faucet_brushed`).
   - Large Ø800 mm circular backlit mirror with brushed brass edge trim and 360° perimeter LED halo glow.
3. `powder_room_compact`:
   - 700 x 420 x 500 mm floating compact powder room vanity in monolithic bone-white micro-cement (`microcement_bone_neutral`).
   - Open display niche in vanity carcass with rolled cotton guest hand towel.
   - Artisanal fluted white ceramic vessel sink (`ceramic_vessel_fluted`) with 24 vertical exterior flutes and gunmetal pop-up drain.
   - Tall deck-mounted single-lever mixer faucet in brushed PVD gunmetal (`gunmetal_faucet_pvd`).
   - Vertical pill-shaped / stadium mirror (500 x 950 mm) with recessed warm LED backlight perimeter grazing.

## Origin & Orientation
- **Origin:** (0, 0, 0) at floor level against back wall (wall at `Y = 0`, vanity extends forward into `-Y`).
- Front facing `-Y` towards user and bathroom room interior.

## Materials
- Woods & Solid Surfaces: `wood_smoked_eucalyptus` (#2C221B, rough 0.38), `solid_surface_corian_white` (#F2F1ED, rough 0.22, coat 0.5), `wood_oak_natural` (#C8AE89, rough 0.45).
- Stones & Ceramics: `terrazzo_aggregate_warm` (#DDD6C8, rough 0.32), `microcement_bone_neutral` (#DBD6CC, rough 0.55), `ceramic_vessel_fluted` (#F0EEEA, rough 0.15, coat 0.75).
- Metals: `faucet_matte_black` (#191A1C, metal 0.85), `brass_faucet_brushed` (#CCA452, metal 1.0, rough 0.22), `gunmetal_faucet_pvd` (#32353A, metal 1.0, rough 0.24).
- Mirrors & Illumination: `mirror_glass_reflective` (rough 0.01, metal 1.0), `led_mirror_halo_warm` (emis 10.0), `fabric_towel_white` (#F4F4F2).

## Sources
- Antonio Lupi Design Master Bath Collections — https://www.antoniolupi.it
- Salvatori Luxury Stone & Terrazzo Basins — https://www.salvatoriofficial.com
- Agape Design Italian Architectural Bathrooms — https://www.agapedesign.it
- ASME A112.19.2 / CSA B45.1 Ceramic Plumbing Fixtures Standard
- EN 14688 Sanitary Appliances — Wash Basins — Functional Requirements
