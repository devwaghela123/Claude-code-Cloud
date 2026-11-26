# Asset Specification: `asm_boiler_room` (#124, Tier 5 B2 System Assembly)

Legacy hot-water boiler + diesel/gas burner + inline circulation pump skid assembly for commercial plant-room baseline / retrofit comparison shots.

- **Files:** `build.py`, `asm_boiler_room.blend`, `asm_boiler_room.glb`, `proof.jpg` (3 views, 720p, Cycles 48 spp, 29.29 s total on local CPU).
- **Origin:** plant-room floor Z=0 per variant, front faces −Y, mm/m scale, Z up.

## Variants (measured by `build.py` on the last build)
| Variant | Bounding box (mm) | Tris |
|---|---|---|
| `diesel_fired_boiler_skid`: single horizontal shell boiler (Ø740 × 1300 mm) on steel channel skid with diesel burner, twin inline circulation pumps, expansion vessel & rear flue stub | 2770.0 × 2020.0 × 2692.5 | — |
| `gas_fired_duplex_boiler_plant`: duplex gas-fired shell boiler plant with dual inline pump skids, header manifold, and balanced flue risers | 3300.0 × 2100.0 × 2655.0 | — |
| `aging_industrial_boiler_bay`: weathered industrial boiler bay with twin boilers, heavy flanged manifold, control cabinet & insulated exhaust stack | 3150.0 × 2100.0 × 2740.0 | — |
| **Total** | | **56,216** (≤ 80k) |

## Invariants
- Pivot check passed (`3 root(s) OK`), local CPU only ($0).

