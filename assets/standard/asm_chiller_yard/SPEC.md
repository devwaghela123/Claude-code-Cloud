# Asset Specification: `asm_chiller_yard` (#125, Tier 5 B2 System Assembly)

Air-cooled V-coil commercial chiller + end-suction chilled-water pump skid yard assembly for commercial HVAC plant comparison shots.

- **Files:** `build.py`, `asm_chiller_yard.blend`, `asm_chiller_yard.glb`, `proof.jpg` (3 views, 720p, Cycles 48 spp, 29.01 s total on local CPU).
- **Origin:** concrete yard pad Z=0 per variant, front faces −Y, Z up.

## Variants (measured by `build.py` on the last build)
| Variant | Bounding box (mm) | Tris |
|---|---|---|
| `single_100kw_chiller_pump_skid`: single 100 kW V-coil air-cooled chiller (1.15 × 2.15 × 1.85 m) on spring vibration isolators + dual end-suction pump skid with Victaulic grooved headers | 3100.0 × 2300.0 × 1950.2 | — |
| `duplex_200kw_rooftop_chiller_plant`: duplex 200 kW rooftop air-cooled chiller pair with shared CHW header manifold and pump skid | 3585.0 × 2547.5 × 2205.0 | — |
| `chiller_plus_boiler_legacy_yard`: combined air-cooled chiller + legacy shell boiler yard assembly showing dual-plant footprint | 3400.0 × 2300.0 × 2590.0 | — |
| **Total** | | **29,026** (≤ 80k) |

## Invariants
- Air-cooled condenser rejection (no cooling tower / condenser water riser loops), pivot check passed (`3 root(s) OK`), local CPU only ($0).

