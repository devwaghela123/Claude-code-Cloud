# floor_heating · v1 (12 Nov 2026)

Architectural cutaway floor sections showing hydronic radiant underfloor heating and cooling systems powered by AVITOR. Asset #78 in the AVITOR Standard Kit (Film 01 Residential Support pack).

Build: `cd /tmp && /Users/devwaghela/bpyenv/bin/python "/Users/devwaghela/JIVO DESK/Claude-code-Cloud/assets/standard/floor_heating/build.py"`

## Real Dimensions & Sources
| component | specification | dimensions (W x D x H) | source |
|---|---|---|---|
| serpentine pex screed cutaway | Stepped wet screed floor cutaway with silver foil dimple board, Ø16 mm PEX-a at 150 mm spacing & oak parquet | 1600 x 1600 x 220 mm (concrete: 100 mm, dimple board: 47 mm, screed: 73 mm, parquet: 22 mm) | Uponor Tecto / Rehau Rautherm Wet Screed Systems |
| counterflow spiral tile manifold | Counterflow (snail) bifilar PEX-a spiral on tacker board + 6-port stainless manifold cabinet & porcelain tile | 1600 x 1600 x 650 mm (slab cutaway: 220 mm, manifold cabinet top: 650 mm) | Viega Fonterra / Oventrop Multidis SF Stainless Manifolds |
| dry system aluminium diffuser | Low-profile dry retrofit radiant floor with routed XPS panels, omega aluminium heat spreader plates & laminate | 1600 x 1600 x 180 mm (subfloor: 110 mm, routed XPS + omega plate: 40 mm, laminate: 30 mm) | Uponor Siccus / Roth ClimaComfort Dry System |
| hydronic radiant standards | Pipe pitch, screed cover depth, perimeter expansion strip, and manifold port spacing | Pipe Ø: 16–18 mm, pitch: 150 mm, manifold port pitch: 75 mm | EN 1264-1..5 / ISO 11855 Embedded Radiant Heating & Cooling |

## Bounds & Stats
- `STD_floor_heating__serpentine_pex_screed_cutaway`: 1600.0 x 1600.0 x 220.0 mm, **43,272 tris**
- `STD_floor_heating__counterflow_spiral_tile_manifold`: 1600.0 x 1600.0 x 650.0 mm, **12,204 tris**
- `STD_floor_heating__dry_system_aluminium_diffuser_plates`: 1600.0 x 1600.0 x 180.0 mm, **8,048 tris**
- Total combined triangles across all 3 variants: **63,524 tris** (Within standard asset budget ≤ 80,000 tris).
- Cycles 720p 3-view contact sheet render time (Apple Silicon CPU, 48 samples): **343.32 s**.

## Variants
1. `serpentine_pex_screed_cutaway`:
   - 1600 x 1600 x 220 mm stepped multi-layer architectural cutaway starting from a 100 mm structural concrete slab (`concrete_structural_slab`) with perimeter blue PE expansion foam strips (`foam_perimeter_expansion`).
   - Silver foil-faced EPS castellated dimple board (`insul_foil_castellated`) featuring a 19 x 19 grid of castellated pipe-retaining bosses at 75 mm pitch.
   - Continuous red/orange cross-linked PEX-a heating pipe (`pex_a_pipe_supply_red`, Ø18 mm outer visual profile at 150 mm spacing) routed in a 9-pass serpentine loop with smooth filleted 180° return bends.
   - Stepped cementitious/anhydrite thermal screed layer (`screed_cement_anhydrite`) topped by a stepped 6-plank engineered European oak parquet floor (`wood_oak_engineered_parquet`).
2. `counterflow_spiral_tile_manifold`:
   - 1600 x 1600 mm floor cutaway paired with an exposed wall-mounted 6-port hydronic manifold cabinet (overall height 650 mm).
   - Black grid-printed EPS tacker insulation board (`insul_eps_tacker_grid`) carrying a counterflow (bifilar/snail) spiral pipe layout pairing a red PEX-a supply spiral (`pex_a_pipe_supply_red`) with a parallel blue PEX-a return spiral (`pex_a_pipe_return_blue`) for uniform surface temperature.
   - Stepped thermal screed, adhesive mortar bed (`mortar_tile_adhesive`), and 4 rectified large-format porcelain tiles (`tile_porcelain_large_format`).
   - Powder-coated white manifold cabinet (`cabinet_manifold_powder`) housing brushed stainless steel supply and return collector bars (`steel_manifold_bar`), red/blue ball isolation valves, automatic brass air bleed vents (`brass_hydronic_fitting`), 6 sight-glass flowmeters, and 6 white electro-thermal zone actuators (`actuator_thermostatic_white`).
3. `dry_system_aluminium_diffuser_plates`:
   - 1600 x 1600 x 180 mm low-profile dry retrofit radiant floor cutaway over a 110 mm structural subfloor.
   - Grooved high-density blue XPS insulation panels (`insul_xps_high_density`) with 8 CNC-routed pipe channels at 160 mm spacing.
   - Pre-formed omega-profile aluminium heat spreader plates (`alu_omega_diffuser_plate`) cradling the embedded serpentine PEX-a heating loop.
   - Stepped vapour barrier underlay and 6 floating walnut laminate floor planks (`wood_laminate_floating`).

## Origin & Orientation
- **Origin:** (0, 0, 0) at floor base level at the center of each 1600 x 1600 mm floor section.
- Cutaway steps open towards `-Y` (front) and `+X` (right) for clear multi-layer inspection.

## Materials
- Concrete, Screed & Finishes: `concrete_structural_slab` (#8E9194, rough 0.78), `screed_cement_anhydrite` (#B8B4AC, rough 0.68), `mortar_tile_adhesive` (#9E9D99), `wood_oak_engineered_parquet` (#C29B6C, coat 0.25), `tile_porcelain_large_format` (#E2DFD9, coat 0.65), `wood_laminate_floating` (#7E5A3E, coat 0.20).
- Insulation & Diffusers: `insul_foil_castellated` (#D0D5DA, metal 0.88), `insul_eps_tacker_grid` (#232528), `insul_xps_high_density` (#5B9BD5), `foam_perimeter_expansion` (#3A78B8), `alu_omega_diffuser_plate` (#CFD4D9, metal 1.0).
- Hydronic Piping & Manifold: `pex_a_pipe_supply_red` (#D43828, coat 0.45), `pex_a_pipe_return_blue` (#2668B8, coat 0.45), `steel_manifold_bar` (#C9CED2, metal 1.0), `brass_hydronic_fitting` (#C8A352, metal 1.0), `cabinet_manifold_powder` (#EAEAE6), `actuator_thermostatic_white` (#F2F2EE).

## Sources
- Uponor Tecto & Siccus Radiant Floor Heating/Cooling Systems — https://www.uponor.com
- Rehau Rautherm Speed & Manifold Technology — https://www.rehau.com
- EN 1264-1..5 Water-Based Surface Embedded Heating and Cooling Systems
- ISO 11855 Building Environment Design — Embedded Radiant Heating and Cooling Systems
