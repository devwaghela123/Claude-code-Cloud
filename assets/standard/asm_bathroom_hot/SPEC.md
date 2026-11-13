# Asset Specification: `asm_bathroom_hot` (#120, Tier 5 B2 System Assembly)

Drop-in AVITOR hot-water side assembly connecting an insulated storage tank (300 L / 500 L) via crimson 60 °C hot-water supply and blue cold-water feed piping to rain showers, vanity basins, recirculation manifolds, and spa hydrotherapy units.

- **Files:** `build.py`, `asm_bathroom_hot.blend`, `asm_bathroom_hot.glb`, `proof.jpg` (3 views, 720p, Cycles 48 spp, 50.98 s render / 51.81 s total on local CPU).
- **Origin:** floor centre per variant, front faces −Y, metres, Z up.

## Variants (measured by `build.py` on the last build)
| Variant | Bounding box (m) | Tris |
|---|---|---|
| `single_bathroom_300l_loop`: 300 L AVITOR hot-water tank feeding a thermostatic rain shower and vanity mixer through wall sleeves | 3.800 × 2.000 × 2.300 | 17,890 |
| `dual_ensuite_recirculation_manifold`: 300 L tank with bronze DHW recirculation pump, thermostatic mixing valve, and dual branch headers feeding back-to-back bathrooms | 4.245 × 2.100 × 2.300 | 27,102 |
| `spa_hydro_jacuzzi_header`: high-flow 500 L tank feeding a multi-station spa shower wall and heated hydrotherapy jacuzzi fill manifold | 4.500 × 2.300 × 2.350 | 21,230 |
| **Total** | | **66,222** (≤ 80k) |

## Invariants
- No humans, pivot check passed (`3 root(s) OK`), local CPU only ($0).

